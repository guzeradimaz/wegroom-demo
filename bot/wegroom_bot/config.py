"""Загрузка config.json (цены, породы, интервалы - один файл для сайта и бота) и переменных окружения (.env)."""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

BOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG = BOT_DIR / "config.json"


def _load_dotenv() -> None:
    try:
        from dotenv import load_dotenv
    except ImportError:  # pragma: no cover
        return
    load_dotenv(BOT_DIR / ".env")


def _ids(s: str) -> set[int]:
    return {int(x) for x in s.replace(" ", "").split(",") if x}


@dataclass
class Config:
    raw: dict
    tz: ZoneInfo
    token: str = ""
    admin_ids: set[int] = field(default_factory=set)
    groomer_ids: set[int] = field(default_factory=set)
    demo_mode: bool = True
    db_path: str = str(BOT_DIR / "data" / "wegroom.db")
    http_host: str = "127.0.0.1"
    http_port: int = 8820

    # --- данные из config.json ---
    @property
    def business(self) -> dict:
        return self.raw["business"]

    @property
    def booking_url(self) -> str:
        return self.raw["booking"]["url"]

    @property
    def calculator_url(self) -> str:
        return self.raw["links"]["calculator"]

    @property
    def breeds(self) -> dict[str, dict]:
        return {b["id"]: b for b in self.raw["breeds"]}

    @property
    def sizes(self) -> dict[str, dict]:
        return {s["id"]: s for s in self.raw["sizes"]}

    @property
    def coats(self) -> dict[str, dict]:
        return {c["id"]: c for c in self.raw["coats"]}

    @property
    def services(self) -> dict[str, dict]:
        return {s["id"]: s for s in self.raw["services"]}

    @property
    def extras(self) -> dict[str, dict]:
        return {e["id"]: e for e in self.raw["extras"]}

    @property
    def ages(self) -> dict[str, dict]:
        return {a["id"]: a for a in self.raw["pet"]["ages"]}

    @property
    def flags(self) -> dict[str, dict]:
        return {f["id"]: f for f in self.raw["pet"]["flags"]}

    def weeks_for(self, breed_id: str | None) -> int:
        b = self.breeds.get(breed_id or "")
        return int(b["weeks"]) if b and b.get("weeks") else int(self.raw["reminder"]["default_weeks"])

    def now(self) -> datetime:
        """Местное время без tzinfo (все даты в БД - местные)."""
        return datetime.now(self.tz).replace(tzinfo=None, microsecond=0)

    def is_admin(self, uid: int) -> bool:
        return uid in self.admin_ids

    @property
    def salon_ids(self) -> set[int]:
        """Кому уходит карточка перед визитом: администраторы и грумеры."""
        return self.admin_ids | self.groomer_ids


def parse_config(raw: dict, **env) -> Config:
    return Config(raw=raw, tz=ZoneInfo(raw.get("timezone", "Europe/Minsk")), **env)


def load_config(path: str | Path | None = None) -> Config:
    _load_dotenv()
    path = Path(path or os.getenv("CONFIG_PATH") or DEFAULT_CONFIG)
    raw = json.loads(path.read_text(encoding="utf-8"))
    env = dict(
        token=os.getenv("BOT_TOKEN", ""),
        admin_ids=_ids(os.getenv("ADMIN_IDS", "")),
        groomer_ids=_ids(os.getenv("GROOMER_IDS", "")),
        demo_mode=os.getenv("DEMO_MODE", "1") == "1",
        http_host=os.getenv("HTTP_HOST", "127.0.0.1"),
        http_port=int(os.getenv("HTTP_PORT", "8820")),
    )
    if os.getenv("DB_PATH"):
        env["db_path"] = os.getenv("DB_PATH")
    return parse_config(raw, **env)
