from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .store import add_highlight, get_messages, get_room, init_db, reset_demo, tick_room


app = FastAPI(title="Agent Arena Playground")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/rooms/{room_id}")
def read_room(room_id: str) -> dict:
    try:
        return get_room(room_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Room not found") from None


@app.get("/api/rooms/{room_id}/messages")
def read_messages(room_id: str) -> list[dict]:
    try:
        get_room(room_id)
        return get_messages(room_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Room not found") from None


@app.post("/api/rooms/{room_id}/tick")
def tick(room_id: str) -> dict:
    try:
        return tick_room(room_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Room not found") from None


@app.post("/api/rooms/{room_id}/highlights")
def create_highlight(room_id: str) -> dict:
    try:
        return add_highlight(room_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Room not found") from None


@app.post("/api/rooms/{room_id}/reset")
def reset(room_id: str) -> dict:
    if room_id != "demo":
        raise HTTPException(status_code=404, detail="Room not found")
    return {"room": reset_demo(), "messages": get_messages("demo")}
