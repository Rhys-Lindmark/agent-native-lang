"""Print the standard agentic-eval prompt: python3 eval/agent_prompt.py <run> <task> <lang>"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
run, task, lang = sys.argv[1:4]
ws = ROOT / "eval" / "runs" / run / f"{task}-{lang}"
NAME = {"py": "Python 3.12 (standard library only)",
        "ts": "TypeScript run with Deno 2 (type-checked with `deno check` in strict mode, then `deno run`; no npm packages; read stdin with the Deno API)",
        "rs": "Rust (edition 2024, a single file compiled with rustc, standard library only, no crates)",
        "vow": f"Vow, a new language you have not seen before. Its complete reference is {ROOT}/vow/LANG.md: read it first (reading that one file is allowed)"}
EXT = {"py": "py", "ts": "ts", "rs": "rs", "vow": "vow"}
print(f"""You are taking part in a programming-language evaluation. Write one program in {NAME[lang]}.

Workspace: {ws}
1. Read spec.md and examples.json in the workspace.
2. Write the program to solution.{EXT[lang]} in the workspace. It reads stdin and writes stdout.
3. Check it ONLY with: python3 {ROOT}/eval/check.py {ws}
   This runs the language's static check and the visible examples. Do not run the interpreter/compiler or the program yourself in any other way; the checker is your only way to compile and run. You may run it as often as you like.
4. Hidden tests grade your final solution against every rule in spec.md, so handle all the cases the spec describes, not only the examples.
Rules: stay inside the workspace; do not open or list any other file in the repository (in particular nothing under eval/cases or eval/tasks.py), and do not search the web. Stop when you are confident the solution is correct.
Final message: one line with the number of checker runs, then one line saying whether anything the checker printed helped and how.""")
