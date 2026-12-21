"""Module 4a: asyncio task analyser - task states + coroutine await chains (in-process).

Await chain = who is waiting on whom, e.g. handler -> fetch_user -> parse_json.
This is the in-process equivalent of 'async-aware stack walking'. The external
(Tachyon) version still has to be verified on Python 3.15.
"""
import asyncio


def _chain(coro) -> list[str]:
    chain = []
    seen = 0
    while coro is not None and seen < 50:
        name = getattr(coro, "__qualname__", None) or type(coro).__name__
        chain.append(name)
        coro = getattr(coro, "cr_await", None)
        if coro is not None and not hasattr(coro, "cr_frame"):
            break  # awaiting a Future / non-coroutine: stop
        seen += 1
    return chain


def snapshot_tasks(loop: asyncio.AbstractEventLoop | None = None) -> list[dict]:
    loop = loop or asyncio.get_running_loop()
    out = []
    for t in asyncio.all_tasks(loop):
        coro = t.get_coro()
        out.append({"name": t.get_name(), "done": t.done(),
                    "await_chain": _chain(coro),
                    "location": f"{coro.cr_code.co_filename.split('/')[-1]}:{coro.cr_frame.f_lineno}"
                    if getattr(coro, "cr_frame", None) else None})
    return out


def tasks_to_folded(tasks: list[dict]) -> dict[str, int]:
    folded: dict[str, int] = {}
    for t in tasks:
        key = ";".join(t["await_chain"]) or t["name"]
        folded[key] = folded.get(key, 0) + 1
    return folded
