"""SQLite: хозяева, питомцы (карта питомца), визиты и напоминания о следующей стрижке."""
from __future__ import annotations

import re
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path

from .config import Config

SCHEMA = """
CREATE TABLE IF NOT EXISTS owners (
  id INTEGER PRIMARY KEY, name TEXT NOT NULL DEFAULT '', username TEXT, phone TEXT NOT NULL DEFAULT '',
  created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS pets (
  id INTEGER PRIMARY KEY AUTOINCREMENT, owner_id INTEGER NOT NULL, name TEXT NOT NULL,
  breed_id TEXT, breed_name TEXT NOT NULL DEFAULT '', size TEXT, age TEXT NOT NULL DEFAULT '',
  flags TEXT NOT NULL DEFAULT '', note TEXT NOT NULL DEFAULT '', created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS visits (
  id INTEGER PRIMARY KEY AUTOINCREMENT, pet_id INTEGER NOT NULL, status TEXT NOT NULL DEFAULT 'planned',
  created_at TEXT NOT NULL, done_at TEXT, remind_at TEXT, reminded_at TEXT, photos INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS ix_pets_owner ON pets(owner_id);
CREATE INDEX IF NOT EXISTS ix_visit_due ON visits(status, reminded_at, remind_at);
"""


@dataclass
class Pet:
    id: int
    owner_id: int
    name: str
    breed_id: str | None
    breed_name: str
    size: str | None
    age: str
    flags: list[str]
    note: str


@dataclass
class Visit:
    id: int
    pet_id: int
    status: str
    done_at: datetime | None
    remind_at: datetime | None
    reminded_at: datetime | None
    photos: int


def _dt(s: str | None) -> datetime | None:
    return datetime.fromisoformat(s) if s else None


def _pet(r: sqlite3.Row) -> Pet:
    return Pet(r["id"], r["owner_id"], r["name"], r["breed_id"], r["breed_name"], r["size"], r["age"],
               [f for f in r["flags"].split(",") if f], r["note"])


def _visit(r: sqlite3.Row) -> Visit:
    return Visit(r["id"], r["pet_id"], r["status"], _dt(r["done_at"]), _dt(r["remind_at"]), _dt(r["reminded_at"]), r["photos"])


class Repo:
    def __init__(self, cfg: Config, path: str | None = None):
        self.cfg = cfg
        path = path or cfg.db_path
        if path != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)

    def _now(self) -> str:
        return self.cfg.now().isoformat()

    # --- owners ---
    def touch_owner(self, uid: int, name: str, username: str | None) -> None:
        self.db.execute(
            "INSERT INTO owners(id, name, username, created_at) VALUES(?,?,?,?) "
            "ON CONFLICT(id) DO UPDATE SET name=excluded.name, username=excluded.username",
            (uid, name, username, self._now()))
        self.db.commit()

    def set_phone(self, uid: int, phone: str) -> None:
        self.db.execute("UPDATE owners SET phone=? WHERE id=?", (phone, uid))
        self.db.commit()

    def owner(self, uid: int) -> sqlite3.Row | None:
        return self.db.execute("SELECT * FROM owners WHERE id=?", (uid,)).fetchone()

    # --- pets ---
    def add_pet(self, owner_id: int, name: str, breed_id: str | None, breed_name: str, size: str | None,
                age: str, flags: list[str], note: str = "") -> Pet:
        cur = self.db.execute(
            "INSERT INTO pets(owner_id, name, breed_id, breed_name, size, age, flags, note, created_at) VALUES(?,?,?,?,?,?,?,?,?)",
            (owner_id, name, breed_id, breed_name, size, age, ",".join(flags), note, self._now()))
        self.db.commit()
        return self.pet(int(cur.lastrowid))

    def pet(self, pid: int) -> Pet | None:
        r = self.db.execute("SELECT * FROM pets WHERE id=?", (pid,)).fetchone()
        return _pet(r) if r else None

    def pets_of(self, owner_id: int) -> list[Pet]:
        return [_pet(r) for r in self.db.execute("SELECT * FROM pets WHERE owner_id=? ORDER BY id", (owner_id,))]

    def recent_pets(self, limit: int = 10) -> list[Pet]:
        return [_pet(r) for r in self.db.execute("SELECT * FROM pets ORDER BY id DESC LIMIT ?", (limit,))]

    def search(self, q: str, limit: int = 10) -> list[Pet]:
        """По кличке, породе, имени хозяина или телефону (цифры в любом формате)."""
        q = q.strip().lower()
        digits = re.sub(r"\D", "", q)
        rows = self.db.execute(
            "SELECT p.*, o.name AS oname, o.phone AS ophone, o.username AS ouser FROM pets p "
            "LEFT JOIN owners o ON o.id=p.owner_id ORDER BY p.id DESC").fetchall()
        out = []
        for r in rows:
            text = " ".join(str(r[k] or "") for k in ("name", "breed_name", "oname", "ouser")).lower()
            phone = re.sub(r"\D", "", r["ophone"] or "")
            if (q and q in text) or (len(digits) >= 4 and digits in phone):
                out.append(_pet(r))
        return out[:limit]

    def count_pets(self) -> int:
        return self.db.execute("SELECT COUNT(*) FROM pets").fetchone()[0]

    # --- visits ---
    def plan_visit(self, pet_id: int) -> Visit:
        r = self.db.execute("SELECT id FROM visits WHERE pet_id=? AND status='planned' ORDER BY id DESC", (pet_id,)).fetchone()
        if r:
            return self.visit(r["id"])
        cur = self.db.execute("INSERT INTO visits(pet_id, created_at) VALUES(?,?)", (pet_id, self._now()))
        self.db.commit()
        return self.visit(int(cur.lastrowid))

    def visit(self, vid: int) -> Visit | None:
        r = self.db.execute("SELECT * FROM visits WHERE id=?", (vid,)).fetchone()
        return _visit(r) if r else None

    def finish_visit(self, vid: int, weeks: int, photos: int = 0) -> Visit:
        done = self.cfg.now()
        self.db.execute("UPDATE visits SET status='done', done_at=?, remind_at=?, reminded_at=NULL, photos=photos+? WHERE id=?",
                        (done.isoformat(), (done + timedelta(weeks=weeks)).isoformat(), photos, vid))
        self.db.commit()
        return self.visit(vid)

    def add_photo(self, vid: int) -> None:
        self.db.execute("UPDATE visits SET photos=photos+1 WHERE id=?", (vid,))
        self.db.commit()

    def planned_count(self) -> int:
        return self.db.execute("SELECT COUNT(*) FROM visits WHERE status='planned'").fetchone()[0]

    def due(self, now: datetime, owner_id: int | None = None, force: bool = False) -> list[Visit]:
        q = "SELECT v.* FROM visits v JOIN pets p ON p.id=v.pet_id WHERE v.status='done' AND v.reminded_at IS NULL"
        args: list = []
        if not force:
            q += " AND v.remind_at<=?"
            args.append(now.isoformat())
        if owner_id is not None:
            q += " AND p.owner_id=?"
            args.append(owner_id)
        return [_visit(r) for r in self.db.execute(q + " ORDER BY v.remind_at", args)]

    def mark_reminded(self, vid: int) -> None:
        self.db.execute("UPDATE visits SET reminded_at=? WHERE id=?", (self._now(), vid))
        self.db.commit()

    def snooze(self, vid: int, days: int) -> Visit:
        at = self.cfg.now() + timedelta(days=days)
        self.db.execute("UPDATE visits SET remind_at=?, reminded_at=NULL WHERE id=?", (at.isoformat(), vid))
        self.db.commit()
        return self.visit(vid)

    # --- demo ---
    def reset_owner(self, uid: int) -> None:
        ids = [r["id"] for r in self.db.execute("SELECT id FROM pets WHERE owner_id=?", (uid,))]
        for pid in ids:
            self.db.execute("DELETE FROM visits WHERE pet_id=?", (pid,))
        self.db.execute("DELETE FROM pets WHERE owner_id=?", (uid,))
        self.db.execute("DELETE FROM owners WHERE id=?", (uid,))
        self.db.commit()
