"""Калькулятор цены и поиск породы. Те же правила - в public/shared/pricing.js (сайт и эмуляторы);
tests/test_js_pricing.py сверяет обе реализации.

Цена = база услуги по размеру × коэффициент шерсти (для услуг с "coat": true) + доп. услуги,
каждая граница округляется до 5 BYN.
"""
from __future__ import annotations

import math
import re


def norm(text: str) -> str:
    t = (text or "").lower().replace("ё", "е").replace("-", " ")
    t = re.sub(r"[^\w\s]", " ", t)
    return " " + re.sub(r"\s+", " ", t).strip() + " "


def round5(x: float) -> int:
    return int(math.floor(x / 5 + 0.5) * 5)


def find_breeds(raw: dict, text: str, limit: int = 6) -> list[str]:
    """Id пород, упомянутых в тексте. Более длинный ключ важнее: «той пудель» -> только той-пудель,
    потому что «пудел» (большой пудель) входит в найденный ключ «той пудел»."""
    t = norm(text)
    found: list[tuple[int, str, list[str]]] = []
    for i, b in enumerate(raw["breeds"]):
        ks = [norm(k).strip() for k in b["keys"] if norm(k).strip() in t]
        if ks:
            found.append((i, b["id"], ks))
    all_keys = [k for _, _, ks in found for k in ks]
    keep = [(i, bid, ks) for i, bid, ks in found
            if not all(any(k != o and k in o for o in all_keys) for k in ks)]
    keep.sort(key=lambda x: (-max(len(k) for k in x[2]), x[0]))
    return [bid for _, bid, _ in keep][:limit]


def quote(raw: dict, service: str, breed: str | None = None, size: str | None = None,
          coat: str | None = None, extras: list[str] | tuple = ()) -> dict:
    breeds = {b["id"]: b for b in raw["breeds"]}
    b = breeds.get(breed or "") or {}
    size = size or b.get("size") or "s"
    coat = coat or b.get("coat") or "long"
    svc = next(s for s in raw["services"] if s["id"] == service)
    coat_obj = next(c for c in raw["coats"] if c["id"] == coat)
    k = coat_obj["k"] if svc.get("coat") else 1.0
    lo, hi = svc["price"][size]
    lo, hi = round5(lo * k), round5(hi * k)
    lines = [{"label": svc["name"], "min": lo, "max": hi}]
    for eid in extras:
        e = next((x for x in raw["extras"] if x["id"] == eid), None)
        if not e:
            continue
        a, z = e["price"][size]
        lines.append({"label": e["name"], "min": a, "max": z})
        lo += a
        hi += z
    return {
        "service": service, "breed": b.get("id"), "size": size, "coat": coat, "k": k,
        "min": lo, "max": hi, "lines": lines,
        "applicable": coat not in svc.get("not_for", []),
        "weeks": int(b.get("weeks") or raw["reminder"]["default_weeks"]),
    }


def fmt_range(lo: int, hi: int, cur: str = "BYN") -> str:
    return f"{lo} {cur}" if lo == hi else f"{lo}-{hi} {cur}"
