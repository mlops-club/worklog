# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml"]
# ///
"""worklog: personal work journal fed by Claude Code hooks.

  worklog.py stop                 Stop hook (stdin JSON)
  worklog.py remind               UserPromptSubmit hook (stdin JSON)
  worklog.py report [--day D]     intents opened on day D (local), with output tokens
"""
import argparse
import fcntl
import glob
import json
import os
import re
import sys
from datetime import date, datetime, timezone
from pathlib import Path


# ---------------------------------------------------------------- paths
def data_dir() -> Path:
    return Path(os.environ.get("WORKLOG_DIR") or Path.home() / ".worklog")


def projects_dir() -> Path:
    return Path(os.environ.get("CLAUDE_PROJECTS_DIR") or Path.home() / ".claude" / "projects")


def log_path() -> Path:
    return data_dir() / "worklog.jsonl"


def default_requester() -> str:
    p = data_dir() / "settings.yaml"
    try:
        import yaml
        return str((yaml.safe_load(p.read_text()) or {}).get("default_requester") or "unknown")
    except Exception:
        return "unknown"


# ---------------------------------------------------------------- store
def read_events() -> list[dict]:
    out = []
    try:
        with open(log_path()) as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        out.append(json.loads(line))
                    except json.JSONDecodeError:
                        print("worklog: skipping bad log line", file=sys.stderr)
    except FileNotFoundError:
        pass
    return out


def append(event: dict) -> None:
    """One O_APPEND write of one line; earlier lines are never touched."""
    data_dir().mkdir(parents=True, exist_ok=True)
    line = (json.dumps(event, ensure_ascii=False) + "\n").encode()
    fd = os.open(log_path(), os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
    try:
        os.write(fd, line)
    finally:
        os.close(fd)


def open_intent(fields: dict) -> str:
    """Under a file lock: mint next wl number, append intent_opened."""
    data_dir().mkdir(parents=True, exist_ok=True)
    with open(data_dir() / "worklog.lock", "a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            nums = [int(m.group(1)) for e in read_events()
                    if e.get("event") == "intent_opened"
                    and (m := re.fullmatch(r"wl-(\d+)", str(e.get("id", ""))))]
            new_id = f"wl-{max(nums, default=0) + 1}"
            append({"event": "intent_opened", "id": new_id, **fields})
            return new_id
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)


def current_intent(session_id: str, events: list[dict] | None = None) -> str | None:
    cur = None
    for e in events if events is not None else read_events():
        if e.get("event") == "prompt_filed" and e.get("session_id") == session_id:
            cur = e.get("intent_id")
    return cur


# ---------------------------------------------------------------- transcript
def read_jsonl(path) -> list[dict]:
    out = []
    with open(path) as f:
        for line in f:
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return out


def _text_of(content) -> str:
    if isinstance(content, str):
        return content
    return "\n".join(b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text")


def is_human_prompt(x: dict) -> bool:
    if x.get("type") != "user" or x.get("isMeta") or x.get("isSidechain") or x.get("isCompactSummary"):
        return False
    content = (x.get("message") or {}).get("content")
    if isinstance(content, list) and any(isinstance(b, dict) and b.get("type") == "tool_result" for b in content):
        return False
    kind = (x.get("origin") or {}).get("kind")
    if kind is not None and kind != "human":  # e.g. task-notification
        return False
    text = _text_of(content).strip()
    if not text:
        return False
    if kind is None and (text.startswith("[Request interrupted")
                         or text.startswith("This session is being continued")):
        return False
    return bool(x.get("promptId"))


def last_prompt(log: list[dict]) -> tuple[int, dict] | None:
    for i in range(len(log) - 1, -1, -1):
        if is_human_prompt(log[i]):
            return i, log[i]
    return None


def final_assistant_text(log: list[dict], after: int) -> str:
    for x in reversed(log[after + 1:]):
        if x.get("type") == "assistant" and not x.get("isSidechain"):
            t = _text_of((x.get("message") or {}).get("content") or [])
            if t.strip():
                return t
    return ""


def parse_declaration(text: str) -> dict:
    out = {}
    for key in ("Intent", "Why", "Requester"):
        ms = re.findall(rf"^[ \t]*{key}:[ \t]*(.+?)[ \t]*$", text, flags=re.M)
        if ms:
            out[key.lower()] = ms[-1]
    return out


# ---------------------------------------------------------------- stop
def cmd_stop() -> None:
    hook = json.load(sys.stdin)
    session_id = hook["session_id"]
    log = read_jsonl(Path(hook["transcript_path"]).expanduser())
    lp = last_prompt(log)
    if not lp:
        return
    idx, prompt = lp
    prompt_id, at = prompt["promptId"], prompt["timestamp"]
    events = read_events()
    if any(e.get("event") == "prompt_filed" and e.get("prompt_id") == prompt_id
           and e.get("session_id") == session_id for e in events):
        return  # Stop can fire more than once per prompt; file each prompt once
    decl = parse_declaration(final_assistant_text(log, idx))
    intent_id = None
    if decl.get("intent"):
        intent_id = open_intent({
            "intent": decl["intent"],
            "why": decl.get("why") or "unknown",
            "requester": decl.get("requester") or default_requester(),
            "requester_source": "stated" if decl.get("requester") else "assumed",
            "session_id": session_id,
            "prompt_id": prompt_id,
            "at": at,
        })
    else:
        intent_id = current_intent(session_id)
    append({"event": "prompt_filed", "prompt_id": prompt_id, "session_id": session_id,
            "intent_id": intent_id, "at": at})


# ---------------------------------------------------------------- remind
def cmd_remind() -> None:
    hook = json.load(sys.stdin)
    events = read_events()
    cur = current_intent(hook.get("session_id", ""), events)
    if cur:
        text = next((e["intent"] for e in events if e.get("event") == "intent_opened" and e.get("id") == cur), "")
        state = f"Current intent: {cur} {text}."
    else:
        state = "There is no current intent for this session yet."
    msg = (state + " If this prompt opens a new intent, end your reply with an "
           "'Intent:' line and a 'Why:' line, each on a line of its own, plus a "
           "'Requester:' line if someone other than the user asked for the work.")
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit",
                                             "additionalContext": msg}}))


# ---------------------------------------------------------------- tokens
def session_files(session_id: str) -> list[str]:
    base = str(projects_dir())
    return (sorted(glob.glob(f"{base}/*/{session_id}.jsonl"))
            + sorted(glob.glob(f"{base}/*/{session_id}/subagents/*.jsonl")))


def tokens_by_prompt(session_id: str) -> dict[str, int]:
    """prompt_id -> output tokens, each API response (message.id) counted once."""
    lines = []
    for f in session_files(session_id):
        lines.extend(read_jsonl(f))
    by_uuid = {x["uuid"]: x for x in lines if x.get("uuid")}
    memo: dict[str, str | None] = {}

    def prompt_of(x: dict) -> str | None:
        path, cur, res = [], x, None
        while cur is not None:
            u = cur.get("uuid")
            if u in memo:
                res = memo[u]
                break
            path.append(u)
            if cur.get("type") == "user" and cur.get("promptId"):
                res = cur["promptId"]
                break
            cur = by_uuid.get(cur.get("parentUuid"))
        for u in path:
            memo[u] = res
        return res

    best: dict[str, tuple[str | None, int]] = {}  # message.id -> (prompt, tokens)
    for x in lines:
        if x.get("type") != "assistant":
            continue
        msg = x.get("message") or {}
        n = (msg.get("usage") or {}).get("output_tokens")
        if not isinstance(n, int):
            continue
        key = msg.get("id") or x.get("requestId") or x.get("uuid")
        p = prompt_of(x)
        old = best.get(key)
        best[key] = (old[0] or p if old else p, max(n, old[1]) if old else n)
    out: dict[str, int] = {}
    for p, n in best.values():
        if p:
            out[p] = out.get(p, 0) + n
    return out


# ---------------------------------------------------------------- report
def parse_at(s: str) -> datetime | None:
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone()
    except Exception:
        return None


def fmt(dt: datetime | None, raw: str = "") -> str:
    return dt.strftime("%Y-%m-%d %H:%M:%S %Z") if dt else raw


def cmd_report(day: str | None) -> None:
    target = date.fromisoformat(day) if day else datetime.now().astimezone().date()
    events = read_events()
    opened = [e for e in events if e.get("event") == "intent_opened"]
    filed: dict[str, list[dict]] = {}
    for e in events:
        if e.get("event") == "prompt_filed" and e.get("intent_id"):
            filed.setdefault(e["intent_id"], []).append(e)
    tok_cache: dict[str, dict[str, int]] = {}
    rows = 0
    for i, e in enumerate(opened):
        start = parse_at(e["at"])
        if not start or start.date() != target:
            continue
        nxt = next((o for o in opened[i + 1:] if o["session_id"] == e["session_id"]), None)
        end = fmt(parse_at(nxt["at"]), nxt["at"]) if nxt else ""
        prompts = filed.get(e["id"], [])
        total = 0
        for p in prompts:
            sid = p["session_id"]
            if sid not in tok_cache:
                tok_cache[sid] = tokens_by_prompt(sid)
            total += tok_cache[sid].get(p["prompt_id"], 0)
        print(f"{e['id']}  {e['intent']}")
        print(f"    requester: {e['requester']} ({e['requester_source']})")
        print(f"    start: {fmt(start)}   end: {end}   prompts: {len(prompts)}   output tokens: {total:,}")
        rows += 1
    if not rows:
        print(f"No intents opened on {target}.")


# ---------------------------------------------------------------- main
def main() -> int:
    ap = argparse.ArgumentParser(prog="worklog")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("stop")
    sub.add_parser("remind")
    r = sub.add_parser("report")
    r.add_argument("--day")
    args = ap.parse_args()
    try:
        if args.cmd == "stop":
            cmd_stop()
        elif args.cmd == "remind":
            cmd_remind()
        else:
            cmd_report(args.day)
    except Exception as exc:  # hooks must never block Claude
        print(f"worklog {args.cmd}: {type(exc).__name__}: {exc}", file=sys.stderr)
        if args.cmd == "report":
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
