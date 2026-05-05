# LunaWatch — Real-time GitHub PR Intelligence Hub

LunaWatch is a webhook-driven FastAPI app that listens for GitHub pull request events, analyzes the diff using Claude AI, and streams the code review live to a dashboard via WebSockets.

**How it works:**
1. A PR is opened or updated on GitHub
2. GitHub sends a webhook to `/webhook/github`
3. The server immediately returns 200 and spawns a background task
4. The background task fetches the PR diff from the GitHub API and sends it to Claude
5. Claude's review streams token-by-token to all connected dashboard clients via WebSocket
6. The live dashboard at `/` renders the review in real-time as it arrives

**Features:**
- Instant webhook response (non-blocking background processing)
- Token-by-token AI review streaming via WebSocket
- HMAC-SHA256 webhook signature verification
- Live dashboard with streaming markdown rendering
- Handles concurrent PRs simultaneously

## Quick Start

### Start the development server

```bash
uv run fastapi dev
```

Visit http://localhost:8000

### Deploy to FastAPI Cloud

> FastAPI Cloud is currently in private beta. Join the waitlist at https://fastapicloud.com

```bash
uv run fastapi deploy
```

## Project Structure

```
LunaNix/
├── main.py                  # FastAPI app, routes, static mount
├── config.py                # Environment variables (pydantic-settings)
├── connection_manager.py    # WebSocket broadcast manager
├── routers/
│   ├── webhook.py           # POST /webhook/github
│   └── ws.py                # WebSocket /ws/reviews
├── services/
│   ├── github_service.py    # HMAC verification + GitHub diff fetching
│   └── ai_service.py        # Claude streaming analysis
└── static/dashboard.html    # Live streaming dashboard UI
```

## Environment Variables

Copy `.env.example` to `.env` and fill in your keys:

```
ANTHROPIC_API_KEY=sk-ant-...
GITHUB_TOKEN=ghp_...
GITHUB_WEBHOOK_SECRET=any-secret-string-you-choose
```

## GitHub Webhook Setup

1. Deploy the app to FastAPI Cloud (`uv run fastapi deploy`)
2. Go to your GitHub repo → Settings → Webhooks → Add webhook
3. Set the Payload URL to `https://<your-app-url>/webhook/github`
4. Set Content type to `application/json`
5. Set the Secret to match your `GITHUB_WEBHOOK_SECRET`
6. Select the **Pull requests** event

## Learn More

- [FastAPI Documentation](https://fastapi.tiangolo.com)
- [FastAPI Cloud](https://fastapicloud.com)
