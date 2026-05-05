import json
import logging

from fastapi import APIRouter, BackgroundTasks, HTTPException, Request

from connection_manager import manager
from services.ai_service import analyze_pr_and_stream
from services.github_service import fetch_pr_diff, verify_webhook_signature

logger = logging.getLogger(__name__)
router = APIRouter()

HANDLED_ACTIONS = {"opened", "synchronize", "reopened"}


@router.post("/webhook/github")
async def github_webhook(request: Request, background_tasks: BackgroundTasks):
    payload = await request.body()

    signature = request.headers.get("X-Hub-Signature-256", "")
    if not verify_webhook_signature(payload, signature):
        raise HTTPException(status_code=401, detail="Invalid webhook signature")

    event = request.headers.get("X-GitHub-Event", "")
    if event != "pull_request":
        return {"status": "ignored", "event": event}

    data = json.loads(payload)
    action = data.get("action", "")
    if action not in HANDLED_ACTIONS:
        return {"status": "ignored", "action": action}

    pr = data["pull_request"]
    repo = data["repository"]

    pr_info = {
        "number": pr["number"],
        "title": pr["title"],
        "author": pr["user"]["login"],
        "repo": repo["full_name"],
        "url": pr["html_url"],
        "changed_files": pr.get("changed_files", 0),
        "additions": pr.get("additions", 0),
        "deletions": pr.get("deletions", 0),
    }

    logger.info("Queuing review for PR #%d in %s", pr_info["number"], pr_info["repo"])
    background_tasks.add_task(_process_pr, pr_info)

    return {"status": "processing", "pr_number": pr_info["number"]}


async def _process_pr(pr_info: dict):
    try:
        diff = await fetch_pr_diff(pr_info["repo"], pr_info["number"])
        await analyze_pr_and_stream(pr_info, diff)
    except Exception as exc:
        logger.exception("Failed to process PR #%d", pr_info["number"])
        await manager.broadcast({
            "type": "error",
            "message": f"Failed to process PR #{pr_info['number']}: {exc}",
            "pr_number": pr_info["number"],
        })
