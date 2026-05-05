from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from routers import webhook, ws

app = FastAPI(
    title="LunaWatch",
    description="Real-time GitHub PR Intelligence Hub",
    version="0.1.0",
)

app.mount("/static", StaticFiles(directory="static"), name="static")
app.include_router(webhook.router)
app.include_router(ws.router)


@app.get("/", include_in_schema=False)
async def dashboard():
    return FileResponse("static/dashboard.html")


@app.get("/health")
async def health():
    return {"status": "ok"}
