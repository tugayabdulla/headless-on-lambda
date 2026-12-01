"""Wraps a recipe's handler to show what each call leaves behind.

The harness adds this file to a recipe's image and runs `_probe.handler`
instead of `handler.handler`. Before each call it prints one line,

    PROBE {"processes": {...}, "rss_mb": ..., "tmp_mb": ..., "tmp_top": {...}}

describing what earlier calls in the same execution environment left running
and left in /tmp. Lambda freezes the environment as soon as a call returns, so
a browser or driver process that a call did not end is still there when the
next call starts. The response is passed through unchanged.
"""

import json
import os
import time

import handler as recipe

PAGE_MB = os.sysconf("SC_PAGE_SIZE") / 2**20


def _stat(pid: str) -> tuple[str, str, int] | None:
    """(name, state, parent pid) of a process, or None if it is gone."""
    try:
        with open(f"/proc/{pid}/stat") as f:
            data = f.read()
    except OSError:
        return None
    # The name is in parentheses and may itself contain spaces or parentheses.
    name = data[data.index("(") + 1 : data.rindex(")")]
    state, ppid = data[data.rindex(")") + 2 :].split()[:2]
    return name, state, int(ppid)


def _rss_mb(pid: str) -> float:
    try:
        with open(f"/proc/{pid}/statm") as f:
            return int(f.read().split()[1]) * PAGE_MB
    except (OSError, IndexError, ValueError):
        return 0.0


def _own_line() -> set[str]:
    """This process and its ancestors: the runtime itself."""
    pids, pid = set(), os.getpid()
    while pid > 0 and str(pid) not in pids:
        pids.add(str(pid))
        info = _stat(str(pid))
        pid = info[2] if info else 0
    return pids


def _tmp_usage() -> tuple[float, dict[str, float]]:
    total, top = 0, {}
    try:
        entries = list(os.scandir("/tmp"))
    except OSError:
        return 0.0, {}
    for entry in entries:
        size = 0
        if entry.is_dir(follow_symlinks=False):
            for dirpath, _, files in os.walk(entry.path):
                for name in files:
                    try:
                        size += os.lstat(os.path.join(dirpath, name)).st_size
                    except OSError:
                        pass
        else:
            try:
                size = entry.stat(follow_symlinks=False).st_size
            except OSError:
                pass
        total += size
        top[entry.name] = size
    largest = sorted(top.items(), key=lambda kv: kv[1], reverse=True)[:5]
    return round(total / 2**20, 1), {k: round(v / 2**20, 1) for k, v in largest if v}


# Processes that exist before the first call belong to the runtime.
_baseline = {p for p in os.listdir("/proc") if p.isdigit()}


def snapshot() -> dict:
    own = _own_line()
    processes: dict[str, int] = {}
    rss = 0.0
    for pid in os.listdir("/proc"):
        if not pid.isdigit() or pid in own or pid in _baseline:
            continue
        info = _stat(pid)
        if info is None:
            continue
        name, state, _ = info
        key = f"{name} (zombie)" if state == "Z" else name
        processes[key] = processes.get(key, 0) + 1
        rss += _rss_mb(pid)
    tmp_mb, tmp_top = _tmp_usage()
    return {
        "processes": dict(sorted(processes.items())),
        "rss_mb": round(rss, 1),
        "tmp_mb": tmp_mb,
        "tmp_top": tmp_top,
    }


def handler(event, context):
    started = time.monotonic()
    state = snapshot()
    state["probe_ms"] = round((time.monotonic() - started) * 1000, 1)
    print("PROBE " + json.dumps(state), flush=True)
    return recipe.handler(event, context)
