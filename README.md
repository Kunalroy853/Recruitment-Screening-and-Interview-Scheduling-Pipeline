# Recruitment Screening and Interview Scheduling Pipeline

CSE476 / CA2 / Q4 — sequential multi-agent classroom project.

## Features

- **Parser:** extracts exact comma-separated skills, months of experience and education from labelled résumé text.
- **Matcher:** scores SQL (40), Excel (35), and at least 6 months of experience (25); education is stored but not scored.
- **Ranker:** sorts by descending score, then candidate ID for deterministic ties; creates the top-2 shortlist.
- **Reviewer:** flags unexpected scoring fields and the report's listed sensitive terms in rationales. Any flag halts scheduling.
- **Scheduler:** assigns sorted unique slots in shortlist order; unavailable slots are marked `pending`.
- **Coordinator:** delegates stages sequentially, shares one run-state dictionary and appends stage events to JSONL.
- **Semantic Kernel:** optional framework execution path; local mode requires no SDK.

The included `case.json` is the synthetic case from the report. Expected scores are C01=100, C02=75, C03=60; C01 and C02 are shortlisted and receive the 10:00 and 10:30 IST slots on 1 December 2026.

## Requirements

Python 3.10+ (the report used Python 3.12). To run the framework mode, install the listed dependency:

```bash
python -m pip install -r requirements.txt
```

## Run

From this project folder:

```bash
python demo.py
```

Local deterministic mode (no external service or model key):

```bash
python demo.py --local
```

Run automated tests:

```bash
python -m unittest -v
```

The demo appends stage summaries to `run.jsonl`. Each invocation has a distinct run ID. The full evidence and appointments are retained in the returned in-memory state and printed by the demo.

## Project layout

```text
recruitment_pipeline/
├── agents/
│   ├── coordinator.py
│   ├── matcher.py
│   ├── parser.py
│   ├── ranker.py
│   ├── reviewer.py
│   └── scheduler.py
├── tests/
│   └── test_pipeline.py
├── case.json
├── demo.py
├── requirements.txt
└── README.md
```

## Limitations

This is a deterministic educational demo over labelled synthetic résumés, not a validated hiring model. The reviewer's sensitive-term list is intentionally limited and cannot establish fairness for unrestricted text. It does not book a real calendar. Framework mode should be tested in the target environment after installing Semantic Kernel.
