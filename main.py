from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from config import settings
from nova.api import router
from nova.database import database
from nova.websockets import ConnectionManager
from nova.scheduler import start as start_scheduler, stop as stop_scheduler


PROJECT_ROOT = Path(__file__).resolve().parent


@asynccontextmanager
async def lifespan(app: FastAPI):
    if database.connection is None:
        database.initialize()
    start_scheduler()
    yield
    stop_scheduler()
    database.close()


app = FastAPI(
    title="NOVA AI OS",
    version="3.0.0",
    description="Local-first personal AI operating system",
    lifespan=lifespan,
)
app.include_router(router, prefix="/api")
app.mount("/static", StaticFiles(directory=str(PROJECT_ROOT / "frontend")), name="frontend")
manager = ConnectionManager()
app.state.websocket_manager = manager


@app.get("/")
async def dashboard():
    return FileResponse(str(PROJECT_ROOT / "frontend" / "index.html"))


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    key = websocket.query_params.get("key")
    if not settings.auth_token or key != settings.auth_token:
        await websocket.close(code=1008)
        return
    await manager.connect(websocket)
    try:
        while True:
            payload = await websocket.receive_text()
            await manager.broadcast({"type": "client_message", "payload": payload})
    except WebSocketDisconnect:
        manager.disconnect(websocket)


if __name__ == "__main__":
    import uvicorn

    if not settings.auth_token:
        raise RuntimeError("NOVA API authentication token is required")
    print(f"NOVA API key: {settings.auth_token}")
    uvicorn.run("main:app", host=settings.host, port=settings.port, reload=False)
