from fastapi import APIRouter, WebSocket, WebSocketDisconnect

router = APIRouter(
    tags=["Real-Time Updates"]
)


class ConnectionManager:

    def __init__(self):
        self.active_connections = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        disconnected = []

        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                disconnected.append(connection)

        for connection in disconnected:
            self.disconnect(connection)


manager = ConnectionManager()
# WEBSOCKET REAL-TIME CONNECTION
@router.websocket("/ws/realtime")
async def websocket_endpoint(websocket: WebSocket):

    await manager.connect(websocket)

    try:
        await websocket.send_json({
            "type": "connection",
            "message": "Connected to Sales Analytics Real-Time Updates",
            "active_connections": len(manager.active_connections),
        })

        while True:
            message = await websocket.receive_text()

            await manager.broadcast({
                "type": "update",
                "message": message,
                "active_connections": len(manager.active_connections),
            })

    except WebSocketDisconnect:
        manager.disconnect(websocket)

        await manager.broadcast({
            "type": "status",
            "message": "A client disconnected",
            "active_connections": len(manager.active_connections),
        })