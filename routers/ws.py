from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from connection_manager import manager

router = APIRouter()


@router.websocket("/ws/reviews")
async def reviews_websocket(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)
