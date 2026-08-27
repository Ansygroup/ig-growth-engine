import asyncio
import json
from typing import Dict, Set
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from .state_store import StateStore

app = FastAPI()
state_store = StateStore()

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: Set[WebSocket] = set()

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.add(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.discard(websocket)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except:
                # Remove broken connections
                self.active_connections.discard(connection)

manager = ConnectionManager()

# Event models (based on asyncapi.yaml)
class BaseEvent(BaseModel):
    type: str
    timestamp: str  # ISO format

class PublishDayStarted(BaseEvent):
    type: str = "publishDayStarted"

class PublishDayCompleted(BaseEvent):
    type: str = "publishDayCompleted"
    success: bool

class PublishDayFailed(BaseEvent):
    type: str = "publishDayFailed"
    error: str

class ReportStarted(BaseEvent):
    type: str = "reportStarted"

class ReportCompleted(BaseEvent):
    type: str = "reportCompleted"
    success: bool

class ReportFailed(BaseEvent):
    type: str = "reportFailed"
    error: str

# Union type for incoming events
from typing import Union
EventType = Union[
    PublishDayStarted,
    PublishDayCompleted,
    PublishDayFailed,
    ReportStarted,
    ReportCompleted,
    ReportFailed
]

@app.post("/events")
async def receive_event(event: EventType):
    """Receive an event from a job and update the state."""
    # Convert event to dict for storage
    event_dict = event.dict()
    # Update state with the latest event
    current_state = state_store.get_state()
    current_state.update(event_dict)
    state_store.set_state("latest_event", event_dict)
    # Also keep a history of events? For simplicity, just latest.
    # Broadcast the updated state to all WebSocket clients
    await broadcast_state()
    return {"status": "received"}

async def broadcast_state():
    """Broadcast the current state to all WebSocket connections."""
    state = state_store.get_state()
    message = json.dumps(state)
    await manager.broadcast(message)

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        # Send current state immediately
        await websocket.send_text(json.dumps(state_store.get_state()))
        while True:
            # Keep connection alive, ignore incoming messages
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        print(f"WebSocket error: {e}")
        manager.disconnect(websocket)

@app.get("/", response_class=HTMLResponse)
async def get_dashboard():
    """Serve a simple dashboard to view the state."""
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>IG Growth Engine Orchestration Dashboard</title>
        <script>
            let ws = null;
            function connect() {
                ws = new WebSocket(`ws://${window.location.host}/ws`);
                ws.onmessage = function(event) {
                    const data = JSON.parse(event.data);
                    document.getElementById('state').textContent = JSON.stringify(data, null, 2);
                };
                ws.onclose = function() {
                    setTimeout(connect, 3000); // Reconnect after 3 seconds
                };
                ws.onerror = function(error) {
                    console.error("WebSocket error:", error);
                };
            }
            window.onload = connect;
        </script>
        <style>
            body { font-family: sans-serif; margin: 20px; }
            #state { white-space: pre-wrap; background: #f4f4f4; padding: 10px; border: 1px solid #ccc; height: 300px; }
        </style>
    </head>
    <body>
        <h1>IG Growth Engine Orchestration Dashboard</h1>
        <div id="state">Waiting for connection...</div>
    </body>
    </html>
    """
    return HTMLResponse(content=html)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)