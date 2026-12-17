# agent-native-lang

What makes a programming language agent-native? This repo holds an eval
harness, raw results from 1,300 one-shot samples and 42 agent runs on 17 tasks, and Vow, a small
prototype language built to test the answer.

- **Findings:** [MEMO.md](MEMO.md). The page is at https://ai.rhyslindmark.com/agent-native.
- **All tables, regenerated from raw data:** [eval/results/summary.md](eval/results/summary.md) (`python3 eval/report.py`).
- **Prior-art survey:** [research/prior-art.md](research/prior-art.md).
- **Vow language reference** (the whole thing, about 2.6k tokens): [vow/LANG.md](vow/LANG.md).

## Layout

| path | what |
|---|---|
| `eval/tasks.py` | 17 stdin→stdout tasks: spec, Python reference, visible examples, seeded hidden-case generator |
| `eval/cases/` | generated visible and hidden cases (`python3 eval/tasks.py` rebuilds them) |
| `eval/langs.py` | per-language static check, build and run (Python, TypeScript/Deno 2, Rust, Vow) |
| `eval/check.py` | the checker agents use: static check plus visible examples, logged to `check_log.jsonl` |
| `eval/grade.py` | hidden-test grading |
| `eval/oneshot.py` | one shot plus one repair through OpenRouter (default `deepseek/deepseek-v4.1-flash-1017`) |
| `eval/setup_ws.py`, `eval/agent_prompt.py` | workspaces and the prompt for Claude agent runs |
| `eval/mutate.py` | mutation analysis: where injected bugs get caught |
| `eval/gate_audit.py` | when an agent's own checks fail: real bug or wrong test? |
| `eval/ablate_selftest.py` | paired run: the same mutants with and without the model's asserts |
| `eval/report.py` | every results table from the raw files |
| `eval/runs/` | raw outputs: every attempt, checker log and result row |
| `vow/` | the Vow compiler (TypeScript on Deno): `vow check | build | run file.vow` |

## Reproduce

Needs Python 3.12, Deno 2 and rustc. The one-shot runs read `OPENROUTER_API_KEY`
from `~/.config/keys.env`.

```bash
python3 eval/tasks.py                     # rebuild cases
python3 eval/oneshot.py --langs py --tasks roman --samples 2
python3 eval/report.py > eval/results/summary.md
vow/vow check vow/examples/intervals.vow
```

Versions are tagged: `vow-v0`, `vow-v0.1`, `vow-v0.2`. Held-out task set 2 was
committed before any v0.2 change.

MIT license.
