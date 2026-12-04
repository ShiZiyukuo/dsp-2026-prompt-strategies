# -*- coding: utf-8 -*-
"""Run the four prompt versions against an OpenAI-compatible chat endpoint.

The model endpoint, model id and sampling parameters are NOT hard-coded:
configure them through environment variables before running:

    set LLM_API=http://127.0.0.1:8080/v1/chat/completions
    set LLM_MODEL=<your-model-id>
    set LLM_TEMPERATURE=0.7
    set LLM_MAX_TOKENS=600

Only ONE variable changes between versions: the prompt text.
Raw responses are saved to logs/v1.json ... logs/v3b.json and the readable
replies to logs/outputs.md.
"""
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parent
API = os.environ.get("LLM_API", "http://127.0.0.1:8080/v1/chat/completions")
MODEL = os.environ.get("LLM_MODEL", "")
TEMPERATURE = float(os.environ.get("LLM_TEMPERATURE", "0.7"))
MAX_TOKENS = int(os.environ.get("LLM_MAX_TOKENS", "600"))
SYSTEM = os.environ.get("LLM_SYSTEM", "你是一个乐于助人的中文助手。")

VERSIONS = [
    ("v1", "v1_zero_shot.md"),
    ("v2", "v2_role_format.md"),
    ("v3", "v3_cot_json.md"),
    ("v3b", "v3b_cot_json_v2.md"),
]


def discover_model():
    """Ask the served endpoint which model id it exposes; fall back to LLM_MODEL."""
    base = API.rsplit("/chat/completions", 1)[0]
    try:
        with urllib.request.urlopen(base + "/models", timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return data["data"][0]["id"]
    except Exception as exc:  # noqa: BLE001
        print(f"  model discovery failed ({exc}); using {MODEL!r}")
        return MODEL


def call(prompt_text, model, retries=3):
    body = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": prompt_text},
        ],
        "temperature": TEMPERATURE,
        "max_tokens": MAX_TOKENS,
        "stream": False,
    }
    data = json.dumps(body, ensure_ascii=False).encode("utf-8")
    last = None
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(API, data=data, headers={"Content-Type": "application/json"})
            t0 = time.time()
            with urllib.request.urlopen(req, timeout=600) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
            return payload, time.time() - t0
        except Exception as exc:  # noqa: BLE001
            last = exc
            print(f"  attempt {attempt}/{retries} failed: {exc}")
            time.sleep(2 * attempt)
    raise RuntimeError(f"all retries failed: {last}")


def main():
    model = discover_model() or MODEL
    print(f"model = {model}")
    notes = (BASE / "data" / "meeting_notes.md").read_text(encoding="utf-8")
    out_lines = ["# 四版提示词的原始输出\n"]
    for name, fname in VERSIONS:
        prompt = (BASE / "prompts" / fname).read_text(encoding="utf-8")
        full = prompt.replace("{{MEETING_NOTES}}", notes)
        print(f"[{name}] calling ...")
        payload, elapsed = call(full, model)
        reply = payload["choices"][0]["message"]["content"]
        usage = payload.get("usage", {})
        (BASE / "logs" / f"{name}.json").write_text(
            json.dumps({"version": name, "prompt_file": fname, "request": {
                "model": model, "temperature": TEMPERATURE, "max_tokens": MAX_TOKENS,
                "system": SYSTEM, "user": full},
                "response": payload, "elapsed_s": round(elapsed, 3)},
                ensure_ascii=False, indent=2), encoding="utf-8")
        out_lines.append(f"\n## {name}（{fname}）  {usage.get('completion_tokens','?')} tokens / {elapsed:.1f} s\n")
        out_lines.append(reply)
        print(f"  done in {elapsed:.1f}s")
    (BASE / "logs" / "outputs.md").write_text("\n".join(out_lines), encoding="utf-8")
    print("saved logs/outputs.md")


if __name__ == "__main__":
    main()
