import json
import uuid
from datetime import datetime, timezone
import aiosqlite
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from agent_studio.interfaces.base_session import SessionManagerInterface
from agent_studio.core.config import settings


class SQLiteSessionManager(SessionManagerInterface):
    def __init__(self, db_path: str = settings.SQLITE_DB_PATH):
        self.db_path = db_path

    async def initialize_db(self):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY,
                    metadata TEXT,
                    user_payload TEXT,
                    created_at TEXT,
                    status TEXT DEFAULT 'active'
                )
            """)
            await db.execute("""
                CREATE TABLE IF NOT EXISTS events (
                    event_id TEXT PRIMARY KEY,
                    session_id TEXT,
                    event_type TEXT,
                    status TEXT,
                    payload TEXT,
                    timestamp TEXT,
                    user_payload TEXT
                )
            """)
            await db.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id TEXT PRIMARY KEY,
                    user_name TEXT NOT NULL,
                    email TEXT,
                    tenant_id TEXT,
                    org_id TEXT,
                    role TEXT DEFAULT 'user',
                    extra TEXT,
                    is_active INTEGER DEFAULT 1,
                    created_at TEXT,
                    updated_at TEXT
                )
            """)
            # Migration: add columns to existing tables if missing
            async with db.execute("PRAGMA table_info(sessions)") as cursor:
                columns = [row[1] async for row in cursor]
                if "created_at" not in columns:
                    await db.execute("ALTER TABLE sessions ADD COLUMN created_at TEXT")
                if "status" not in columns:
                    await db.execute(
                        "ALTER TABLE sessions ADD COLUMN status TEXT DEFAULT 'active'"
                    )
                if "user_payload" not in columns:
                    await db.execute(
                        "ALTER TABLE sessions ADD COLUMN user_payload TEXT"
                    )

            async with db.execute("PRAGMA table_info(events)") as cursor:
                event_cols = [row[1] async for row in cursor]
                if "user_payload" not in event_cols:
                    await db.execute("ALTER TABLE events ADD COLUMN user_payload TEXT")

            await db.commit()

    async def create_session(
        self,
        session_id: str,
        metadata: Dict[str, Any],
        user_payload: Dict[str, Any] = None,
    ) -> None:
        await self.initialize_db()
        now = datetime.now(timezone.utc).isoformat() + "Z"
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "INSERT OR IGNORE INTO sessions (session_id, metadata, user_payload, created_at, status) VALUES (?, ?, ?, ?, ?)",
                (
                    session_id,
                    json.dumps(metadata),
                    json.dumps(user_payload) if user_payload else None,
                    now,
                    "active",
                ),
            )
            await db.commit()

    async def add_event(
        self, session_id: str, event: BaseModel, user_payload: Dict[str, Any] = None
    ) -> None:
        await self.initialize_db()
        event_dict = event.model_dump()
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """
                INSERT INTO events (event_id, session_id, event_type, status, payload, timestamp, user_payload)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(event_id) DO UPDATE SET
                    session_id = excluded.session_id,
                    event_type = excluded.event_type,
                    status = excluded.status,
                    payload = excluded.payload,
                    timestamp = excluded.timestamp,
                    user_payload = COALESCE(excluded.user_payload, events.user_payload)
                """,
                (
                    event_dict["event_id"],
                    session_id,
                    event_dict["event_type"],
                    event_dict["status"],
                    json.dumps(event_dict["payload"]),
                    str(event_dict["timestamp"]),
                    json.dumps(user_payload) if user_payload else None,
                ),
            )
            await db.commit()

    async def get_events(self, session_id: str) -> List[Dict[str, Any]]:
        await self.initialize_db()
        events = []
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(
                "SELECT event_id, session_id, event_type, status, payload, timestamp, user_payload FROM events WHERE session_id = ? ORDER BY rowid ASC",
                (session_id,),
            ) as cursor:
                async for row in cursor:
                    payload = json.loads(row[4]) if row[4] else {}
                    # Normalize tool name field for frontend compatibility
                    if (
                        isinstance(payload, dict)
                        and "tool_name" in payload
                        and "name" not in payload
                    ):
                        payload["name"] = payload["tool_name"]

                    events.append(
                        {
                            "event_id": row[0],
                            "session_id": row[1] or session_id,
                            "conversation_id": row[1] or session_id,
                            "timestamp": row[5],
                            "event_type": row[2],
                            "status": row[3],
                            "payload": payload,
                            "user_payload": (
                                json.loads(row[6]) if len(row) > 6 and row[6] else None
                            ),
                        }
                    )
        return events

    async def get_chat_history(self, session_id: str) -> List[Any]:
        from langchain_core.messages import HumanMessage, AIMessage

        events = await self.get_events(session_id)
        messages = []
        for evt in events:
            evt_type = evt.get("event_type")
            payload = evt.get("payload", {})
            if evt_type == "user_message":
                content = payload.get("content", "")
                if content:
                    messages.append(HumanMessage(content=content))
            elif evt_type in ["agent_finished", "plan_generated"]:
                response = (
                    payload.get("response")
                    or payload.get("text")
                    or payload.get("goal")
                )
                if response and isinstance(response, str):
                    messages.append(AIMessage(content=response))
        return messages

    async def get_sessions_by_user(
        self, user_id: str = None, tenant_id: str = None
    ) -> List[Dict[str, Any]]:
        await self.initialize_db()
        results = []
        async with aiosqlite.connect(self.db_path) as db:
            query = "SELECT session_id, metadata, user_payload FROM sessions WHERE user_payload IS NOT NULL"
            async with db.execute(query) as cursor:
                async for row in cursor:
                    up = json.loads(row[2]) if row[2] else {}
                    if user_id and up.get("user_id") != user_id:
                        continue
                    if tenant_id and up.get("tenant_id") != tenant_id:
                        continue
                    results.append(
                        {
                            "session_id": row[0],
                            "metadata": json.loads(row[1]) if row[1] else {},
                            "user_payload": up,
                        }
                    )
        return results

    # ─── User CRUD ────────────────────────────────────────────────

    async def create_user(
        self,
        user_name: str,
        email: Optional[str] = None,
        tenant_id: Optional[str] = None,
        org_id: Optional[str] = None,
        role: str = "user",
        extra: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        await self.initialize_db()
        user_id = f"user_{uuid.uuid4().hex[:8]}"
        now = datetime.now(timezone.utc).isoformat()
        async with aiosqlite.connect(self.db_path) as db:
            # Check email uniqueness if provided
            if email:
                async with db.execute(
                    "SELECT user_id FROM users WHERE email = ? AND is_active = 1",
                    (email,),
                ) as cursor:
                    existing = await cursor.fetchone()
                    if existing:
                        raise ValueError(
                            f"A user with email '{email}' already exists (user_id={existing[0]})"
                        )
            await db.execute(
                "INSERT INTO users (user_id, user_name, email, tenant_id, org_id, role, extra, is_active, created_at, updated_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, 1, ?, ?)",
                (
                    user_id,
                    user_name,
                    email,
                    tenant_id,
                    org_id,
                    role,
                    json.dumps(extra) if extra else None,
                    now,
                    now,
                ),
            )
            await db.commit()
        return {
            "user_id": user_id,
            "user_name": user_name,
            "email": email,
            "tenant_id": tenant_id,
            "org_id": org_id,
            "role": role,
            "extra": extra,
            "is_active": True,
            "created_at": now,
            "updated_at": now,
        }

    async def get_user(self, user_id: str) -> Optional[Dict[str, Any]]:
        await self.initialize_db()
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(
                "SELECT user_id, user_name, email, tenant_id, org_id, role, extra, is_active, created_at, updated_at "
                "FROM users WHERE user_id = ?",
                (user_id,),
            ) as cursor:
                row = await cursor.fetchone()
                if not row:
                    return None
                return {
                    "user_id": row[0],
                    "user_name": row[1],
                    "email": row[2],
                    "tenant_id": row[3],
                    "org_id": row[4],
                    "role": row[5],
                    "extra": json.loads(row[6]) if row[6] else None,
                    "is_active": bool(row[7]),
                    "created_at": row[8],
                    "updated_at": row[9],
                }

    async def list_users(
        self, tenant_id: Optional[str] = None, include_inactive: bool = False
    ) -> List[Dict[str, Any]]:
        await self.initialize_db()
        results = []
        async with aiosqlite.connect(self.db_path) as db:
            if tenant_id:
                if include_inactive:
                    query = "SELECT user_id, user_name, email, tenant_id, org_id, role, extra, is_active, created_at, updated_at FROM users WHERE tenant_id = ?"
                else:
                    query = "SELECT user_id, user_name, email, tenant_id, org_id, role, extra, is_active, created_at, updated_at FROM users WHERE tenant_id = ? AND is_active = 1"
                params = (tenant_id,)
            else:
                if include_inactive:
                    query = "SELECT user_id, user_name, email, tenant_id, org_id, role, extra, is_active, created_at, updated_at FROM users"
                else:
                    query = "SELECT user_id, user_name, email, tenant_id, org_id, role, extra, is_active, created_at, updated_at FROM users WHERE is_active = 1"
                params = ()
            async with db.execute(query, params) as cursor:
                async for row in cursor:
                    results.append(
                        {
                            "user_id": row[0],
                            "user_name": row[1],
                            "email": row[2],
                            "tenant_id": row[3],
                            "org_id": row[4],
                            "role": row[5],
                            "extra": json.loads(row[6]) if row[6] else None,
                            "is_active": bool(row[7]),
                            "created_at": row[8],
                            "updated_at": row[9],
                        }
                    )
        return results

    async def update_user(
        self, user_id: str, updates: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        await self.initialize_db()
        # Only allow updating specific fields
        allowed_fields = {"user_name", "email", "tenant_id", "org_id", "role", "extra"}
        filtered = {k: v for k, v in updates.items() if k in allowed_fields}
        if not filtered:
            return await self.get_user(user_id)

        now = datetime.now(timezone.utc).isoformat()
        filtered["updated_at"] = now

        # Handle extra field JSON serialization
        if "extra" in filtered and filtered["extra"] is not None:
            filtered["extra"] = json.dumps(filtered["extra"])

        set_clause = ", ".join(f"{k} = ?" for k in filtered)
        values = list(filtered.values()) + [user_id]

        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                f"UPDATE users SET {set_clause} WHERE user_id = ? AND is_active = 1",
                values,
            )
            await db.commit()
        return await self.get_user(user_id)

    async def delete_user(self, user_id: str) -> bool:
        """Soft-delete: sets is_active = 0."""
        await self.initialize_db()
        now = datetime.now(timezone.utc).isoformat()
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                "UPDATE users SET is_active = 0, updated_at = ? WHERE user_id = ? AND is_active = 1",
                (now, user_id),
            )
            await db.commit()
            return cursor.rowcount > 0

    async def user_exists(self, user_id: str) -> bool:
        """Check if an active user exists."""
        await self.initialize_db()
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(
                "SELECT 1 FROM users WHERE user_id = ? AND is_active = 1",
                (user_id,),
            ) as cursor:
                return await cursor.fetchone() is not None
