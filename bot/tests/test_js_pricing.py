"""Калькулятор на сайте (public/shared/pricing.js) считает так же, как бот (pricing.py)."""
import json
import shutil
import subprocess

import pytest

from wegroom_bot import pricing

from .conftest import BOT

JS = BOT.parent / "public" / "shared" / "pricing.js"
PHRASES = ["Сколько стоит стрижка моего шпица?", "той-пудель", "пудель", "Ши-тцу", "метис", "цверг", "абырвалг", "золотистый ретривер"]


@pytest.mark.skipif(not shutil.which("node"), reason="node не установлен")
def test_js_matches_python(raw):
    cases = [(s["id"], b["id"], e) for s in raw["services"] for b in raw["breeds"] for e in ([], ["mats"], ["mats", "parasites"])]
    script = f"""
const P = require({json.dumps(str(JS))});
const raw = {json.dumps(raw, ensure_ascii=False)};
const cases = {json.dumps(cases)};
const phrases = {json.dumps(PHRASES, ensure_ascii=False)};
console.log(JSON.stringify({{
  q: cases.map(([s, b, e]) => {{ const r = P.quote(raw, s, b, null, null, e); return [r.min, r.max, r.size, r.coat, r.applicable, r.weeks]; }}),
  f: phrases.map(t => P.findBreeds(raw, t))
}}));
"""
    out = json.loads(subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True).stdout)
    py_q = [[r["min"], r["max"], r["size"], r["coat"], r["applicable"], r["weeks"]]
            for r in (pricing.quote(raw, s, b, extras=e) for s, b, e in cases)]
    assert out["q"] == py_q
    assert out["f"] == [pricing.find_breeds(raw, t) for t in PHRASES]
