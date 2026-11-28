"""Run the recruitment screening and interview scheduling demonstration."""
import argparse
import asyncio
import json
from pathlib import Path
from agents.coordinator import run


async def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--local", action="store_true", help="run without Semantic Kernel")
    parser.add_argument("--case", default="case.json", help="path to case JSON")
    parser.add_argument("--log", default="run.jsonl", help="append-only JSONL trace path")
    args = parser.parse_args()
    case = json.loads(Path(args.case).read_text(encoding="utf-8"))
    state = await run(case, args.log, use_kernel=not args.local)
    print(f"Execution mode: {state['mode']}")
    for event in state["trace"]:
        print(f"{event['agent']:<12} {event['result']}")
    if state.get("review_flags"):
        print("Review flags:", state["review_flags"])
        return
    print("\nRank  ID   SQL  Excel  Exp.  Total  Interview on 1 Dec (IST)")
    for rank, cid in enumerate(state["ranked"], 1):
        profile = state["profiles"][cid]
        sql = profile["evidence"]["SQL"][0]
        excel = profile["evidence"]["Excel"][0]
        exp = profile["evidence"]["experience"][0]
        slot = state["appointments"].get(cid, "Outside shortlist")
        print(f"{rank:<5} {cid:<4} {sql:<4} {excel:<6} {exp:<5} {profile['score']:<6} {slot}")
    print("\nEvidence:")
    for cid in state["ranked"]:
        print(f"{cid}: {state['profiles'][cid]['reason']}")


if __name__ == "__main__":
    asyncio.run(main())
