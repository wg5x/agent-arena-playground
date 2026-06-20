import json
import sqlite3
from pathlib import Path
from typing import Any

from .demo_data import AGENTS, INITIAL_MESSAGES, INITIAL_ROOM, SCRIPTED_STEPS


ROOT = Path(__file__).resolve().parents[2]
DB_PATH = ROOT / "data" / "agent_arena.sqlite3"


def _json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False)


def _load(value: str | None, fallback: Any) -> Any:
    if value is None:
        return fallback
    return json.loads(value)


def connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with connect() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS rooms (
              id TEXT PRIMARY KEY,
              title TEXT NOT NULL,
              topic TEXT NOT NULL,
              round INTEGER NOT NULL,
              status TEXT NOT NULL,
              focus TEXT NOT NULL,
              heat INTEGER NOT NULL,
              highlight TEXT NOT NULL,
              translation TEXT NOT NULL,
              saved_highlights INTEGER NOT NULL,
              step_index INTEGER NOT NULL,
              assumptions_json TEXT NOT NULL,
              agent_states_json TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS messages (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              room_id TEXT NOT NULL,
              seq INTEGER NOT NULL,
              kind TEXT NOT NULL,
              agent_id TEXT,
              time TEXT,
              state TEXT,
              heat INTEGER,
              content TEXT NOT NULL,
              tags_json TEXT NOT NULL,
              hot INTEGER NOT NULL DEFAULT 0,
              manager INTEGER NOT NULL DEFAULT 0,
              FOREIGN KEY(room_id) REFERENCES rooms(id)
            );
            """
        )

        existing = conn.execute("SELECT id FROM rooms WHERE id = ?", ("demo",)).fetchone()
        if existing:
            return

        room = INITIAL_ROOM
        conn.execute(
            """
            INSERT INTO rooms (
              id, title, topic, round, status, focus, heat, highlight,
              translation, saved_highlights, step_index, assumptions_json,
              agent_states_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                room["id"],
                room["title"],
                room["topic"],
                room["round"],
                room["status"],
                room["focus"],
                room["heat"],
                room["highlight"],
                room["translation"],
                room["saved_highlights"],
                0,
                _json(room["assumptions"]),
                _json(room["agent_states"]),
            ),
        )
        for seq, message in enumerate(INITIAL_MESSAGES, start=1):
            insert_message(conn, "demo", seq, message)


def reset_demo() -> dict[str, Any]:
    with connect() as conn:
        conn.execute("DELETE FROM messages WHERE room_id = ?", ("demo",))
        conn.execute("DELETE FROM rooms WHERE id = ?", ("demo",))
    init_db()
    return get_room("demo")


def insert_message(
    conn: sqlite3.Connection,
    room_id: str,
    seq: int,
    message: dict[str, Any],
) -> None:
    conn.execute(
        """
        INSERT INTO messages (
          room_id, seq, kind, agent_id, time, state, heat, content,
          tags_json, hot, manager
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            room_id,
            seq,
            message.get("kind", "message"),
            message.get("agent_id"),
            message.get("time"),
            message.get("state"),
            message.get("heat"),
            message["content"],
            _json(message.get("tags", [])),
            int(bool(message.get("hot"))),
            int(bool(message.get("manager"))),
        ),
    )


def _room_from_row(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "id": row["id"],
        "title": row["title"],
        "topic": row["topic"],
        "round": row["round"],
        "status": row["status"],
        "focus": row["focus"],
        "heat": row["heat"],
        "highlight": row["highlight"],
        "translation": row["translation"],
        "savedHighlights": row["saved_highlights"],
        "stepIndex": row["step_index"],
        "assumptions": _load(row["assumptions_json"], []),
        "agentStates": _load(row["agent_states_json"], []),
        "agents": AGENTS,
        "hasNext": row["step_index"] < len(SCRIPTED_STEPS),
    }


def get_room(room_id: str) -> dict[str, Any]:
    with connect() as conn:
        row = conn.execute("SELECT * FROM rooms WHERE id = ?", (room_id,)).fetchone()
    if row is None:
        raise KeyError(room_id)
    return _room_from_row(row)


def get_messages(room_id: str) -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT * FROM messages WHERE room_id = ? ORDER BY seq ASC, id ASC",
            (room_id,),
        ).fetchall()
    return [
        {
            "id": row["id"],
            "kind": row["kind"],
            "agentId": row["agent_id"],
            "time": row["time"],
            "state": row["state"],
            "heat": row["heat"],
            "content": row["content"],
            "tags": _load(row["tags_json"], []),
            "hot": bool(row["hot"]),
            "manager": bool(row["manager"]),
        }
        for row in rows
    ]


def tick_room(room_id: str) -> dict[str, Any]:
    with connect() as conn:
        row = conn.execute("SELECT * FROM rooms WHERE id = ?", (room_id,)).fetchone()
        if row is None:
            raise KeyError(room_id)

        step_index = row["step_index"]
        if step_index >= len(SCRIPTED_STEPS):
            return {"room": _room_from_row(row), "newMessages": []}

        step = SCRIPTED_STEPS[step_index]
        max_seq = conn.execute(
            "SELECT COALESCE(MAX(seq), 0) AS max_seq FROM messages WHERE room_id = ?",
            (room_id,),
        ).fetchone()["max_seq"]
        for offset, message in enumerate(step["messages"], start=1):
            insert_message(conn, room_id, max_seq + offset, message)

        conn.execute(
            """
            UPDATE rooms
            SET round = ?,
                status = ?,
                focus = ?,
                heat = ?,
                highlight = ?,
                translation = ?,
                step_index = ?,
                assumptions_json = ?,
                agent_states_json = ?
            WHERE id = ?
            """,
            (
                step["round"],
                step["status"],
                step["focus"],
                step["heat"],
                step["highlight"],
                step["translation"],
                step_index + 1,
                _json(step["assumptions"]),
                _json(step["agent_states"]),
                room_id,
            ),
        )
        new_rows = conn.execute(
            "SELECT * FROM messages WHERE room_id = ? AND seq > ? ORDER BY seq ASC",
            (room_id, max_seq),
        ).fetchall()
        updated = conn.execute("SELECT * FROM rooms WHERE id = ?", (room_id,)).fetchone()

    return {
        "room": _room_from_row(updated),
        "newMessages": [
            {
                "id": row["id"],
                "kind": row["kind"],
                "agentId": row["agent_id"],
                "time": row["time"],
                "state": row["state"],
                "heat": row["heat"],
                "content": row["content"],
                "tags": _load(row["tags_json"], []),
                "hot": bool(row["hot"]),
                "manager": bool(row["manager"]),
            }
            for row in new_rows
        ],
    }


def add_highlight(room_id: str) -> dict[str, Any]:
    with connect() as conn:
        row = conn.execute("SELECT saved_highlights FROM rooms WHERE id = ?", (room_id,)).fetchone()
        if row is None:
            raise KeyError(room_id)
        saved = row["saved_highlights"] + 1
        conn.execute(
            "UPDATE rooms SET saved_highlights = ? WHERE id = ?",
            (saved, room_id),
        )
        updated = conn.execute("SELECT * FROM rooms WHERE id = ?", (room_id,)).fetchone()
    return _room_from_row(updated)
