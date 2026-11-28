"""Coordinate specialists sequentially, share state and append JSONL trace events."""
from copy import deepcopy
from datetime import datetime, timezone
import json
from pathlib import Path
from uuid import uuid4
from . import parser, matcher, ranker, reviewer, scheduler

STAGES = (parser, matcher, ranker, reviewer, scheduler)


def append_event(state: dict, log: str | Path, agent: str, message: str) -> dict:
    event = {
        "run": state["run"], "mode": state["mode"], "agent": agent,
        "time": datetime.now(timezone.utc).isoformat(), "result": message,
    }
    path = Path(log)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(event, ensure_ascii=False) + "\n")
    state["trace"].append(event)
    return event


async def run_stage(stage, state: dict, kernel=None) -> str:
    """Invoke a stage directly or register its native function with Semantic Kernel."""
    if kernel is None:
        return stage.run(state)
    from semantic_kernel.functions import kernel_function

    @kernel_function(name="execute", description=stage.__doc__ or stage.__name__)
    def execute() -> str:
        return stage.run(state)

    name = stage.__name__.split(".")[-1]
    function = kernel.add_function(plugin_name=name, function=execute)
    return str(await kernel.invoke(function))


async def run(case: dict, log: str | Path = "run.jsonl", *, use_kernel: bool = True) -> dict:
    state = deepcopy(case)
    state.update(run=uuid4().hex, trace=[], appointments={}, review_flags={},
                 mode="semantic-kernel" if use_kernel else "local")
    kernel = None
    if use_kernel:
        from semantic_kernel import Kernel
        kernel = Kernel()
    for stage in STAGES:
        name = stage.__name__.split(".")[-1]
        message = await run_stage(stage, state, kernel)
        append_event(state, log, name, message)
        if state.get("review_flags"):
            break
    return state
