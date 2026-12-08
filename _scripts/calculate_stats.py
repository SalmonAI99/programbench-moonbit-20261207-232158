#!/usr/bin/env python3
"""Recompute _stats/{cost,calls,tokens}.json from per-task *.traj.json files."""
import json
from pathlib import Path

root = Path(__file__).resolve().parent.parent
costs, calls, tokens = {}, {}, {}

for child in sorted(root.iterdir()):
    if not child.is_dir() or child.name.startswith(("_", ".")):
        continue
    traj_path = child / f"{child.name}.traj.json"
    if not traj_path.exists():
        continue
    data = json.loads(traj_path.read_text(encoding="utf-8"))
    info = data.get("info") or {}
    ms = info.get("model_stats") or {}
    costs[child.name] = round(float(ms.get("instance_cost") or 0.0), 6)
    calls[child.name] = int(ms.get("api_calls") or 0)
    out_tok = 0
    for m in data.get("messages") or []:
        u = m.get("usage") or (m.get("extra") or {}).get("usage") or {}
        out_tok += int(u.get("output_tokens") or u.get("completion_tokens") or 0)
    tokens[child.name] = out_tok

stats_dir = root / "_stats"
stats_dir.mkdir(exist_ok=True)
(stats_dir / "cost.json").write_text(json.dumps(costs, indent=2) + "\n", encoding="utf-8")
(stats_dir / "calls.json").write_text(json.dumps(calls, indent=2) + "\n", encoding="utf-8")
(stats_dir / "tokens.json").write_text(json.dumps(tokens, indent=2) + "\n", encoding="utf-8")
print(f"Wrote stats for {len(costs)} tasks into {stats_dir}")
