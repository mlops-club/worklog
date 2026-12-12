import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).parent
SCRIPT = HERE / "worklog.py"


@pytest.fixture
def env(tmp_path):
    d, p = tmp_path / "wl", tmp_path / "projects"
    d.mkdir(); (p / "proj").mkdir(parents=True)
    (d / "settings.yaml").write_text("default_requester: Eric\n")
    return {"dir": d, "proj": p / "proj", "projects": p,
            "env": {**os.environ, "WORKLOG_DIR": str(d), "CLAUDE_PROJECTS_DIR": str(p)}}


def run(env, cmd, stdin="", *args):
    return subprocess.run([sys.executable, str(SCRIPT), cmd, *args], input=stdin, text=True,
                          capture_output=True, env=env["env"])


def jl(path):
    return [json.loads(l) for l in Path(path).read_text().splitlines() if l.strip()]


def user(uuid, parent, pid, ts, text="hi", **kw):
    return {"type": "user", "uuid": uuid, "parentUuid": parent, "promptId": pid, "timestamp": ts,
            "origin": {"kind": "human"}, "message": {"role": "user", "content": text}, **kw}


def tool_result(uuid, parent, pid):
    return {"type": "user", "uuid": uuid, "parentUuid": parent, "promptId": pid,
            "timestamp": "2026-12-12T07:00:00.000Z",
            "message": {"role": "user", "content": [{"type": "tool_result", "content": "x"}]}}


def asst(uuid, parent, text=None, tokens=10, mid=None, **kw):
    content = [{"type": "text", "text": text}] if text else [{"type": "tool_use"}]
    return {"type": "assistant", "uuid": uuid, "parentUuid": parent, "requestId": "req_" + (mid or uuid),
            "message": {"id": mid or "msg_" + uuid, "content": content, "usage": {"output_tokens": tokens}}, **kw}


def write(path, lines):
    Path(path).write_text("".join(json.dumps(l) + "\n" for l in lines))


def stop(env, session, lines):
    t = env["proj"] / f"{session}.jsonl"
    write(t, lines)
    return run(env, "stop", json.dumps({"hook_event_name": "Stop", "session_id": session,
                                        "transcript_path": str(t)}))


def seed_wl7(env):
    first = {"event": "intent_opened", "id": "wl-7", "intent": "Old", "why": "x", "requester": "Eric",
             "requester_source": "assumed", "session_id": "other", "prompt_id": "p0",
             "at": "2026-12-11T05:00:00.000Z"}
    (env["dir"] / "worklog.jsonl").write_text(json.dumps(first) + "\n")
    return first


# 1 ------------------------------------------------------------------
def test_first_behavior(env):
    first = seed_wl7(env)
    ts = "2026-12-12T07:26:21.000Z"
    r = stop(env, "04f016c5", [
        user("u1", None, "b44d3f10", ts, "voice mode keeps hanging after I say over, find out why"),
        asst("a1", "u1", "The over-helper log shows it.\nIntent: Fix the voice mode freeze\n"
                         'Why: VoiceMode hung after "over"'),
    ])
    assert r.returncode == 0, r.stderr
    lines = jl(env["dir"] / "worklog.jsonl")
    assert lines[0] == first
    assert len(lines) == 3
    assert lines[1] == {"event": "intent_opened", "id": "wl-8", "intent": "Fix the voice mode freeze",
                        "why": 'VoiceMode hung after "over"', "requester": "Eric",
                        "requester_source": "assumed", "session_id": "04f016c5",
                        "prompt_id": "b44d3f10", "at": ts}
    assert lines[2] == {"event": "prompt_filed", "prompt_id": "b44d3f10", "session_id": "04f016c5",
                        "intent_id": "wl-8", "at": ts}
    raw = (env["dir"] / "worklog.jsonl").read_text().splitlines()
    assert raw[0] == json.dumps(first)  # earlier line byte-identical


def test_first_intent_is_wl1_and_why_unknown(env):
    stop(env, "s", [user("u", None, "p", "2026-12-12T07:00:00.000Z"), asst("a", "u", "ok\nIntent: Do X")])
    e = jl(env["dir"] / "worklog.jsonl")[0]
    assert e["id"] == "wl-1" and e["why"] == "unknown"


def test_uses_last_occurrences_and_skips_non_human_prompts(env):
    lines = [
        user("u1", None, "p1", "2026-12-12T07:00:00.000Z"),
        asst("a1", "u1", "Intent: Old one"),
        user("u2", "a1", "p2", "2026-12-12T07:10:00.000Z", "do it"),
        tool_result("t1", "u2", "p2"),
        user("m1", "t1", "p2", "2026-12-12T07:11:00.000Z", "meta", isMeta=True),
        user("n1", "t1", "p3", "2026-12-12T07:12:00.000Z", "<task-notification>",
             origin={"kind": "task-notification"}),
        asst("a2", "n1", "Intent: First\nIntent: Second\nWhy: because"),
    ]
    stop(env, "s", lines)
    ev = jl(env["dir"] / "worklog.jsonl")
    assert ev[0]["intent"] == "Second" and ev[0]["prompt_id"] == "p2"
    assert ev[0]["at"] == "2026-12-12T07:10:00.000Z"


# 2 ------------------------------------------------------------------
def test_undeclared_prompt_uses_session_current_intent_and_sessions_are_separate(env):
    t = "2026-12-12T07:00:00.000Z"
    stop(env, "A", [user("u", None, "a1", t), asst("x", "u", "Intent: Alpha")])
    stop(env, "B", [user("u", None, "b1", t), asst("x", "u", "Intent: Beta")])
    stop(env, "A", [user("u", None, "a2", t), asst("x", "u", "just working")])
    stop(env, "B", [user("u", None, "b2", t), asst("x", "u", "just working")])
    stop(env, "C", [user("u", None, "c1", t), asst("x", "u", "nothing declared")])
    ev = jl(env["dir"] / "worklog.jsonl")
    filed = {e["prompt_id"]: e["intent_id"] for e in ev if e["event"] == "prompt_filed"}
    assert filed == {"a1": "wl-1", "b1": "wl-2", "a2": "wl-1", "b2": "wl-2", "c1": None}


def test_same_prompt_filed_once(env):
    lines = [user("u", None, "p", "2026-12-12T07:00:00.000Z"), asst("a", "u", "Intent: X")]
    stop(env, "s", lines); stop(env, "s", lines)
    assert len(jl(env["dir"] / "worklog.jsonl")) == 2


# 3 ------------------------------------------------------------------
def test_requester_stated_vs_assumed(env):
    t = "2026-12-12T07:00:00.000Z"
    stop(env, "A", [user("u", None, "a", t), asst("x", "u", "Intent: One\nRequester: Seth")])
    stop(env, "B", [user("u", None, "b", t), asst("x", "u", "Intent: Two")])
    a, b = [e for e in jl(env["dir"] / "worklog.jsonl") if e["event"] == "intent_opened"]
    assert (a["requester"], a["requester_source"]) == ("Seth", "stated")
    assert (b["requester"], b["requester_source"]) == ("Eric", "assumed")


# 4 ------------------------------------------------------------------
def test_concurrent_opens_get_distinct_ids(env):
    n = 8
    procs = []
    for i in range(n):
        s = f"s{i}"
        t = env["proj"] / f"{s}.jsonl"
        write(t, [user("u", None, f"p{i}", "2026-12-12T07:00:00.000Z"), asst("a", "u", f"Intent: Task {i}")])
        procs.append(subprocess.Popen([sys.executable, str(SCRIPT), "stop"], stdin=subprocess.PIPE,
                                      text=True, env=env["env"]))
        procs[-1].stdin.write(json.dumps({"session_id": s, "transcript_path": str(t)}))
    for p in procs:
        p.stdin.close()
    for p in procs:
        assert p.wait() == 0
    ids = [e["id"] for e in jl(env["dir"] / "worklog.jsonl") if e["event"] == "intent_opened"]
    assert sorted(ids, key=lambda s: int(s[3:])) == [f"wl-{i}" for i in range(1, n + 1)]


# 5 ------------------------------------------------------------------
def test_token_sum_parent_chain_subagent_and_dedupe(env):
    day = "2026-12-12"
    sid = "S1"
    main = [
        user("u1", None, "p1", "2026-12-12T07:00:00.000Z"),
        # one API response written as 2 lines (thinking + tool_use), same message.id and usage
        asst("a1", "u1", None, 100, mid="msg_A", apiBlockIndex=0),
        asst("a2", "a1", None, 100, mid="msg_A", apiBlockIndex=1),
        tool_result("t1", "a2", "p1"),
        {"type": "attachment", "uuid": "att", "parentUuid": "t1"},   # chain passes through non-message lines
        asst("a3", "att", "done", 50, mid="msg_B"),
        user("u2", "a3", "p2", "2026-12-12T08:00:00.000Z"),
        asst("a4", "u2", "other", 7, mid="msg_C"),
    ]
    write(env["proj"] / f"{sid}.jsonl", main)
    sub = env["proj"] / sid / "subagents"; sub.mkdir(parents=True)
    write(sub / "agent-x.jsonl", [
        user("su1", None, "p1", "2026-12-12T07:05:00.000Z", isSidechain=True),  # subagent carries parent's promptId
        asst("sa1", "su1", None, 1000, mid="msg_S"),
        asst("sa2", "sa1", None, 1000, mid="msg_S"),
    ])
    ev = [
        {"event": "intent_opened", "id": "wl-1", "intent": "I1", "why": "w", "requester": "Eric",
         "requester_source": "assumed", "session_id": sid, "prompt_id": "p1", "at": "2026-12-12T07:00:00.000Z"},
        {"event": "prompt_filed", "prompt_id": "p1", "session_id": sid, "intent_id": "wl-1", "at": "2026-12-12T07:00:00.000Z"},
        {"event": "intent_opened", "id": "wl-2", "intent": "I2", "why": "w", "requester": "Eric",
         "requester_source": "assumed", "session_id": sid, "prompt_id": "p2", "at": "2026-12-12T08:00:00.000Z"},
        {"event": "prompt_filed", "prompt_id": "p2", "session_id": sid, "intent_id": "wl-2", "at": "2026-12-12T08:00:00.000Z"},
    ]
    (env["dir"] / "worklog.jsonl").write_text("".join(json.dumps(e) + "\n" for e in ev))
    e2 = {**env["env"], "TZ": "UTC"}
    r = subprocess.run([sys.executable, str(SCRIPT), "report", "--day", day], text=True, capture_output=True, env=e2)
    assert r.returncode == 0, r.stderr
    out = r.stdout
    assert "output tokens: 1,150" in out   # 100 + 50 + 1000, not 100*2 / 1000*2
    assert "output tokens: 7" in out
    assert "end: 2026-12-12 08:00:00 UTC" in out   # wl-1 ends when wl-2 opens
    assert "prompts: 1" in out


# 6 ------------------------------------------------------------------
def test_remind_shape(env):
    r = run(env, "remind", json.dumps({"session_id": "S"}))
    o = json.loads(r.stdout)
    assert list(o) == ["hookSpecificOutput"]
    h = o["hookSpecificOutput"]
    assert h["hookEventName"] == "UserPromptSubmit"
    assert "no current intent" in h["additionalContext"]
    assert "Intent:" in h["additionalContext"] and "Why:" in h["additionalContext"] and "Requester:" in h["additionalContext"]
    t = "2026-12-12T07:00:00.000Z"
    stop(env, "S", [user("u", None, "p", t), asst("a", "u", "Intent: Fix thing")])
    h = json.loads(run(env, "remind", json.dumps({"session_id": "S"})).stdout)["hookSpecificOutput"]
    assert "Current intent: wl-1 Fix thing" in h["additionalContext"]


def test_stop_never_blocks(env):
    r = run(env, "stop", "not json")
    assert r.returncode == 0 and r.stderr
