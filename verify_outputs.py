# -*- coding: utf-8 -*-
"""Verify structured output of v3/v3b: JSON parseability and field completeness."""
import json
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent
FIELDS = ["id", "task", "owner", "due", "priority", "source_topic", "evidence"]


def extract_json(text):
    m = re.search(r"```json\s*(.*?)```", text, re.S)
    if not m:
        m = re.search(r"<json>\s*(.*?)</json>", text, re.S)
    if not m:
        return None, "no json block"
    raw = m.group(1).strip()
    try:
        return json.loads(raw), None
    except Exception as exc:  # noqa: BLE001
        return None, str(exc)


out = {}
for tag in ["v1", "v2", "v3", "v3b"]:
    d = json.load(open(BASE / "logs" / f"{tag}.json", encoding="utf-8"))
    reply = d["reply"]
    info = {
        "tag": tag,
        "chars": len(reply),
        "completion_tokens": d["usage"]["completion_tokens"],
        "finish_reason": d["finish_reason"],
        "elapsed": d["elapsed_seconds"],
        "hit_token_cap": d["usage"]["completion_tokens"] >= 600,
    }
    obj, err = extract_json(reply)
    info["json_parse_error"] = err
    if obj:
        todos = obj.get("todos", [])
        info["todo_count"] = len(todos)
        present = {f: sum(1 for t in todos if f in t) for f in FIELDS}
        info["field_present"] = present
        info["decisions"] = len(obj.get("decisions", []))
        info["task_values"] = [t.get("task") for t in todos]
        info["owners"] = [t.get("owner") for t in todos]
        info["dues"] = [t.get("due") for t in todos]
    out[tag] = info

(BASE / "logs" / "verify.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8"
)
print(json.dumps(out, ensure_ascii=False, indent=2))
