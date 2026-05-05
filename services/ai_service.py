import anthropic

from config import settings
from connection_manager import manager

_client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)

SYSTEM_PROMPT = """You are an expert code reviewer. Analyze the GitHub Pull Request diff and give a structured, insightful review.

Format your response with these exact sections using markdown:

## Summary
What this PR does in 2-3 sentences.

## Potential Issues
Bugs, security concerns, or edge cases. Use bullet points.

## Code Quality
Style, maintainability, and pattern observations.

## Suggestions
Specific, actionable improvements. Use bullet points.

Be concise but thorough. Focus on what matters most."""


async def analyze_pr_and_stream(pr_info: dict, diff: str) -> None:
    await manager.broadcast({"type": "pr_start", "pr": pr_info})

    user_message = (
        f"Review this Pull Request:\n\n"
        f"**Repository:** {pr_info['repo']}\n"
        f"**PR #{pr_info['number']}:** {pr_info['title']}\n"
        f"**Author:** {pr_info['author']}\n"
        f"**Changes:** +{pr_info['additions']} -{pr_info['deletions']} across {pr_info['changed_files']} files\n\n"
        f"**Diff:**\n```diff\n{diff[:6000]}\n```"
    )

    try:
        async with _client.messages.stream(
            model="claude-sonnet-4-6",
            max_tokens=1500,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_message}],
        ) as stream:
            async for text in stream.text_stream:
                await manager.broadcast({
                    "type": "token",
                    "text": text,
                    "pr_number": pr_info["number"],
                })

        await manager.broadcast({"type": "pr_done", "pr_number": pr_info["number"]})

    except Exception as exc:
        await manager.broadcast({
            "type": "error",
            "message": str(exc),
            "pr_number": pr_info["number"],
        })
