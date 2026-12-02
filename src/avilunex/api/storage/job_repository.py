"""SQLite job state with guarded transitions."""

import sqlite3
from contextlib import closing, contextmanager
from pathlib import Path
from time import time


class JobRepository:
    def __init__(self, path: Path) -> None:
        self.path = path
        with self.connection() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS jobs (
                id TEXT PRIMARY KEY, kind TEXT NOT NULL, status TEXT NOT NULL,
                analyzed_frames INTEGER NOT NULL DEFAULT 0, progress REAL,
                reason TEXT, created_at REAL NOT NULL, updated_at REAL NOT NULL
            )""")
            db.execute("BEGIN IMMEDIATE")
            if "owner" not in {row["name"] for row in db.execute("PRAGMA table_info(jobs)")}:
                db.execute("ALTER TABLE jobs ADD COLUMN owner TEXT")
            db.execute("CREATE INDEX IF NOT EXISTS jobs_owner_status ON jobs(owner, status)")

    @contextmanager
    def connection(self):
        with closing(sqlite3.connect(self.path, timeout=10)) as db, db:
            db.row_factory = sqlite3.Row
            yield db

    def create(self, job: str, kind: str, status: str, owner: str | None = None) -> None:
        now = time()
        with self.connection() as db:
            db.execute(
                "INSERT INTO jobs(id, kind, status, created_at, updated_at, owner) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (job, kind, status, now, now, owner),
            )

    def has_active_video(self, owner: str) -> bool:
        with self.connection() as db:
            return (
                db.execute(
                    "SELECT 1 FROM jobs WHERE owner=? AND kind='video' "
                    "AND status IN ('QUEUED','RUNNING') LIMIT 1",
                    (owner,),
                ).fetchone()
                is not None
            )

    def get(self, job: str) -> dict | None:
        with self.connection() as db:
            row = db.execute("SELECT * FROM jobs WHERE id = ?", (job,)).fetchone()
        return dict(row) if row is not None else None

    def transition(self, job: str, previous: str, status: str, reason: str | None = None) -> bool:
        with self.connection() as db:
            result = db.execute(
                "UPDATE jobs SET status=?, reason=?, updated_at=? WHERE id=? AND status=?",
                (status, reason, time(), job, previous),
            )
            return result.rowcount == 1

    def update_progress(self, job: str, count: int, progress: float | None) -> None:
        with self.connection() as db:
            db.execute(
                "UPDATE jobs SET analyzed_frames=?, progress=?, updated_at=? WHERE id=? AND status='RUNNING'",
                (count, progress, time(), job),
            )

    def recover(self) -> list[tuple[str, str]]:
        with self.connection() as db:
            rows = db.execute(
                "UPDATE jobs SET status='FAILED', reason='restart_interrupted', updated_at=? "
                "WHERE status IN ('QUEUED', 'RUNNING') RETURNING id, kind",
                (time(),),
            )
            return [(row["id"], row["kind"]) for row in rows]

    def expired(self, cutoff: float) -> list[str]:
        with self.connection() as db:
            rows = db.execute(
                "SELECT id FROM jobs WHERE updated_at < ? AND status NOT IN ('QUEUED', 'RUNNING')",
                (cutoff,),
            ).fetchall()
        return [row["id"] for row in rows]

    def delete(self, job: str) -> None:
        with self.connection() as db:
            db.execute(
                "DELETE FROM jobs WHERE id=? AND status NOT IN ('QUEUED', 'RUNNING')", (job,)
            )
