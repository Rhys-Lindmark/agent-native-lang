# Prior art: what makes a programming language agent-native?

Survey date: 2026-12-16. This survey is organized by **mechanism** (what a language or tool does), not by name. Every factual claim links to a primary source: official docs, a paper abstract or body, or a repository. Benchmark numbers are as reported by the authors and are mostly not independently replicated. Where a source is self-reported marketing or a single run, the text says so.

---

## 0. Summary of the evidence

1. **Verification is getting cheap enough to matter, and how much automation the verifier does is the main variable.** On the same 2025 benchmark, off-the-shelf LLMs verified 82% of Dafny tasks, 44% of Verus and 27% of Lean ([vericoding, arXiv 2509.22908](https://arxiv.org/abs/2509.22908)). On aligned algorithm tasks the rates are 40.3%, 24.7% and 7.8% ([AlgoVeri, arXiv 2602.09464](https://arxiv.org/abs/2602.09464)). SMT-automated "auto-active" verifiers beat explicit proof construction.
2. **At industrial scale, verification already works on existing languages' binaries.** Claude wrote about 180 million lines of Rocq proving 239 OSS-Fuzz entry points in 123 libraries crash-free ([Anthropic, Oct 2026](https://www.anthropic.com/research/formal-verification)). This is the strongest evidence *for* cheap verification and also *against* needing a new language.
3. **Compositional specs remain hard.** Performance "drops sharply" once specs span several functions ([DafnyComp, arXiv 2509.23061](https://arxiv.org/abs/2509.23061)). Proof success on Lean's Verina is 4.9% ([arXiv 2505.23135](https://arxiv.org/abs/2505.23135)). Real Verus systems proofs cost about $13.65 and 15.3 minutes per task ([VeruSAGE, arXiv 2512.18436](https://arxiv.org/abs/2512.18436)).
4. **The training-data tax is real but shrinking, and documentation in context recovers much of it for simple languages.** Cangjie code generation goes from 3–8% zero-shot to 63–74% with docs plus a tool-using agent ([arXiv 2602.06976](https://arxiv.org/abs/2602.06976)). Vera, a zero-training-data language, scores 98.7% with one skill file in context on a small, saturating benchmark ([VeraBench](https://github.com/aallan/vera-bench)). A semantic gap persists after fine-tuning ([PyLang, arXiv 2605.15607](https://arxiv.org/abs/2605.15607)).
5. **Static checking with machine-readable feedback is the most robust cheap win.** Type constraints cut compile errors by more than half ([arXiv 2504.09246](https://arxiv.org/abs/2504.09246)). GitHub cites a 2025 study finding that 94% of LLM compile errors are type-check failures as one driver of TypeScript becoming #1 ([Octoverse 2025](https://github.blog/news-insights/octoverse/octoverse-a-new-developer-joins-github-every-second-as-ai-leads-typescript-to-1/)).
6. **Little has been measured on content addressing, capabilities and effect typing for agents.** These are design bets, not measured wins.

---

## 1. Compiler as tutor: structured, actionable diagnostics

### Mechanism
- **Rust.** With `rustc --error-format=json`, each diagnostic is a JSON object with a `code`, `spans` (byte offsets, lines and columns), `children`, and optionally a `suggested_replacement` with a `suggestion_applicability` of `MachineApplicable`, `MaybeIncorrect`, `HasPlaceholders` or `Unspecified` ([rustc JSON docs](https://doc.rust-lang.org/rustc/json.html)). Only `MachineApplicable` fixes are meant to be applied automatically (same source). This applicability field is a rare example of a compiler grading its own confidence, so a tool knows which fixes are safe to apply.
- **Truss** emits one JSON object per source-checker failure with `code`, `message`, `primary`, `related`, and `goal` (the source text of the failed clause) when run with `--diagnostic-format=json` ([Truss toolchain reference](https://github.com/finiteloop/truss/blob/main/docs/language/reference-toolchain.md)). Its codes include `proof.postcondition`, `proof.call-precondition`, `proof.stale-evidence` and `source.loan-conflict`. A localized call failure can also include `affine_facts`: the integer premises available on that path (same source).
- **Vera** makes "errors are instructions" a design rule. Every error states what went wrong, why, a concrete fix and a spec reference, and SQL assembled from strings is a compile error (`E207`) that names the placeholder rewrite ([Vera README](https://github.com/aallan/vera)).
- **Gleam** advertises "clear error messages" and no null or exceptions ([gleam.run](https://gleam.run/)).

### Evidence with LLM agents
- RustAssistant (Microsoft, GPT-4) fixed about 74% of real-world Rust compile errors. It fixed 92.59% of micro-benchmarks, 72% of Stack Overflow programs and 73.63% of GitHub commits, and was 2.4× better than Clippy's own auto-fix on lints ([arXiv 2308.05177](https://arxiv.org/abs/2308.05177)).
- In C-to-Rust translation, borrow-checker violations were repaired at an average 74.2% across LLMs ([SafeTrans, arXiv 2505.10708](https://arxiv.org/abs/2505.10708)). Compile errors made up 92.3% of failures in repository-level Rust translation ([RustRepoTrans, arXiv 2411.13990](https://arxiv.org/pdf/2411.13990)). LLMs often break ownership rules or fall back to unsafe constructs. An error-adaptive repair loop reached a 95.51% compile rate with a 1.19% unsafe-file rate on 104 problems ([AdaTrans, arXiv 2606.31706](https://arxiv.org/abs/2606.31706)).
- On SWE-bench Multilingual (SWE-agent with Claude 3.7 Sonnet, 300 tasks), **Rust had the highest resolution rate, 58.14%**. Java followed at 53.49%, JS/TS 34.88%, Go 30.95% and C/C++ 28.57%. Lines changed did not explain the gap ([swebench.com/multilingual](https://swebench.com/multilingual)). Multi-SWE-bench found the opposite with older models: GPT-4o resolved 5.86% in Rust versus 36.20% in Python ([arXiv 2504.02605](https://arxiv.org/abs/2504.02605)). Treat cross-language agent comparisons as fragile.

### Implications
The compiler's output is the agent's main teacher. Diagnostics should be structured (spans plus a stable code), state the failed obligation (Truss's `goal`), carry available facts or a counterexample (Truss `affine_facts`, Vera counterexamples), and label fixes by how safe they are to apply automatically (Rust applicability). The Rust evidence suggests a strict checker does not hurt agents when its errors are actionable. AdaTrans shows the risk: if escape hatches exist (`unsafe`), agents use them to silence errors, so escape hatches must be visible and counted.

---

## 2. Type-constrained generation and static typing

### Mechanism
Decode only tokens that keep the partial program well-typed, or reject type errors at compile time instead of at run time.

### Evidence
- Type-constrained decoding for TypeScript "reduces compilation errors by more than half" and significantly increases functional correctness ([Mündler et al., arXiv 2504.09246](https://arxiv.org/abs/2504.09246)). GitHub's Octoverse cites a 2025 study finding that 94% of LLM-generated compilation errors are type-check failures ([Octoverse 2025](https://github.blog/news-insights/octoverse/octoverse-a-new-developer-joins-github-every-second-as-ai-leads-typescript-to-1/)).
- MoonBit built a token-level sampler that uses parser and static-analyzer feedback to filter out type-incorrect completions. It reports about 3% performance loss and about 0.86 s added delay, and claims a significant improvement in compile rates without giving a number ([MoonBit blog, Apr 2024](https://www.moonbitlang.com/blog/ai-coding)).
- In VeraBench, Python failures were mostly runtime wrong answers (13 versus 3 compile rejections), while the statically checked languages failed up front. This is a single run and self-reported ([VeraBench](https://github.com/aallan/vera-bench)).

### Implications
A type system that catches most LLM errors before execution is the cheapest proven lever. Agent-native design should expose the type checker as an incremental service (for constrained decoding and fast partial checks), not only as a batch compiler.

---

## 3. Cheap machine-checked verification

### Mechanism, two families
- **Auto-active, SMT-backed.** The author writes contracts (`requires`/`ensures`), loop invariants and ghost code, and an SMT solver discharges the obligations. Examples are Dafny, Verus (Rust), F*, Liquid Haskell's refinement types, and Vera's mandatory contracts, which use a three-tier policy: proved, refuted with a counterexample, or else checked at run time ([Vera README](https://github.com/aallan/vera)).
- **Interactive / foundational.** The proof is an explicit term or tactic script checked by a small kernel. Examples are Lean 4 and Rocq. Proof-carrying code ([Necula, POPL 1997](https://bibtex.github.io/POPL-1997-Necula.html)) is the classic version for shipping code: the producer attaches a proof, and the consumer checks it against a safety policy before running the code.

### Evidence: benchmarks
| Benchmark | What it measures | Result |
|---|---|---|
| DafnyBench (2024) | Add hints so 782 Dafny programs verify | Best 67.8% (Claude 3 Opus, ≤10 attempts) ([arXiv 2406.08467](https://arxiv.org/abs/2406.08467)) |
| Vericoding (Sep 2025) | 12,504 specs: code plus proof from spec | Dafny 82%, Verus 44%, Lean 27%. Pure Dafny verification rose from 68% to 96% in a year. NL descriptions "do not significantly improve performance" ([arXiv 2509.22908](https://arxiv.org/abs/2509.22908)) |
| AlgoVeri (Feb 2026) | 77 algorithms, identical contracts across 3 languages | Dafny 40.3%, Verus 24.7%, Lean 7.8%. Verus "collapses" under memory constraints. Iterative repair roughly triples the Dafny pass rate for Gemini-3 ([arXiv 2602.09464](https://arxiv.org/abs/2602.09464)) |
| DafnyComp (2025) | 300 multi-function compositional programs | Performance "drops sharply" relative to single-function tasks ([arXiv 2509.23061](https://arxiv.org/abs/2509.23061)) |
| Clover (2024) | Consistency of code, docstring and Dafny annotations | 87% acceptance of correct examples, 100% rejection of incorrect ones on 60 hand-made examples ([arXiv 2310.17807](https://arxiv.org/abs/2310.17807)) |
| AlphaVerus (Dec 2024) | Bootstraps Verus by translating from Dafny, with tree search on verifier feedback | Verified pass@256: HumanEval-Verus 32.9% and MBPP 65.7%, versus GPT-4o at 27.1% and 35.9% ([arXiv 2412.06176](https://arxiv.org/html/2412.06176)) |
| AutoVerus (OOPSLA 2025) | 150 Verus proof tasks | >90% proved, half in <30 s or 3 LLM calls ([arXiv 2409.13082](https://arxiv.org/abs/2409.13082)) |
| VeruSAGE (Dec 2025) | 849 proof tasks from 8 real Verus systems | ~$13.65 and 15.3 min per task on average. Best model proves 41% of the hardest project with no helper lemmas, at ~$96 per task ([arXiv 2512.18436](https://arxiv.org/abs/2512.18436)) |
| Verina (ICLR 2026) | 189 Lean tasks: code, spec and proof separately | o3: code 72.6%, spec 52.3%, **proof 4.9%** ([arXiv 2505.23135](https://arxiv.org/abs/2505.23135)) |
| miniF2F (math, Lean) | Competition math | Seed-Prover "saturates MiniF2F", proves >50% of PutnamBench and 5 of 6 IMO 2025 problems ([arXiv 2507.23726](https://arxiv.org/abs/2507.23726)) |
| F* (2024) | ~600K lines and 32K definitions of F* | Fine-tuned small models comparable to GPT-4 ([arXiv 2405.01787](https://arxiv.org/abs/2405.01787)) |
| Liquid Haskell XO (ICSE 2025) | LLM-proposed refinement types checked by LH | Up to 94% of functions annotated with a 3B fine-tuned model ([ICSE 2025](https://conf.researchr.org/details/icse-2025/icse-2025-research-track/115/Neurosymbolic-Modular-Refinement-Type-Inference)) |

### Evidence: production scale
- **Anthropic and Theorem (Oct 2026).** Machine-checked Rocq proofs show 239 OSS-Fuzz entry points across 123 libraries never crash on inputs under 64 MB ([Anthropic](https://www.anthropic.com/research/formal-verification)). The proofs total about 180M lines, with a typical proof of about 600K lines for a median 18,000-instruction RISC-V binary, done in a few weeks. Proofs can take "hundreds of millions of tokens", and human review of proof code was essentially unnecessary: humans check only the trusted components. Hundreds of bugs were found and patched (all same source). Limits include single-threaded static musl RISC-V binaries only, and the warning that formal verification does not mean bug-free. Patches had to be audited against reward hacking (same source).
- **Theorem's zlib proof (Dec 2026).** Rocq proofs about compiled riscv64 zlib binaries cover two claims. First, the API driver exits normally on all inputs under 64 MB with no ASan or UBSan-detectable error. Second, `inflate(deflate(x)) = x`. Nine bugs were found ([Theorem](https://theorem.dev/blog/proving-zlib/)). The post does not quantify the AI share or the cost.
- **lf-lean (Feb 2026).** AI agents autonomously verified translations of 1,237 of 1,276 Logical Foundations theorems (97%) from Rocq to Lean. Humans spent about 15 hours, against an estimated 2.5 person-years manually, which the authors call ">350×" ([Theorem](https://theorem.dev/blog/lf-lean/)).
- **Spec reuse.** Theorem argues for writing theorems that scale: generic statements (never crashes, round-trips) reusable across millions of programs instead of bespoke functional specs. Even those generic theorems need deep program-specific lemmas ([Theorem](https://theorem.dev/blog/simple-theorems-are-enough/)).

### Implications
1. Choose SMT-automated contracts as the default surface. Explicit proof terms are where models fail most (Lean 27% versus Dafny 82% on the same benchmark).
2. Low-level memory reasoning hurts. Verus's drop relative to Dafny suggests that ownership plus verification multiplies difficulty, unless the language hides the memory model.
3. Proof size does not matter to agents, but proof *checking* must be fast and trustworthy (small kernel, replayable).
4. A three-tier "prove / refute with counterexample / runtime-check" policy (Vera) gives graceful degradation when proofs fail.
5. Generic theorem templates (no-crash, round-trip, equivalence to a reference) attack the spec-writing bottleneck better than per-function functional specs.

---

## 4. Evidence-carrying packages: proofs as shipped, checkable artifacts (Truss)

### Mechanism
[Truss](https://github.com/finiteloop/truss) (Bret Taylor; repo created 2026-11-30, ~935 stars) describes itself as a language for agent-written software ([repo](https://github.com/finiteloop/truss)). Its stated trade is to optimize for human *verification* rather than human editing, spending tokens at authoring time for lasting correctness ([README](https://github.com/finiteloop/truss/blob/main/README.md)). Its main mechanisms:

- **Contracts and providers.** The package's atomic unit is a contract: types plus functions with verified behavior, including results, accessible memory and state changes. Providers implement contracts and ship a `package.proof` beside the source. Clients reason only from the contract and do not re-verify the provider ([README](https://github.com/finiteloop/truss/blob/main/README.md)). The README claims that checking supplied evidence can be an order of magnitude faster than finding the proof (same source; a claim, not a benchmark).
- **Effects in signatures.** `effects { read(input), write(output) }` is checked. Removing a declared effect yields `undeclared effect or conflicting borrow` ([ch. 8](https://github.com/finiteloop/truss/blob/main/docs/language/08-effects-and-host-interfaces.md)). The host I/O built-ins have distinct effects (`read_stdin`, `write_stdout`, `write_stderr`), and files and sockets go through library contracts with `host_io` (same source). Ownership and borrowing are Rust-like, with disjoint mutable sub-slices and mandatory release of owned resources on every path ([ch. 5](https://github.com/finiteloop/truss/blob/main/docs/language/05-ownership-and-borrowing.md)).
- **Proof checker.** The checker rebuilds every obligation from the typed body, the contract and the resolved dependencies. Trap freedom and termination are separate obligations ([proof-checker.md](https://github.com/finiteloop/truss/blob/main/docs/compiler/proof-checker.md)). Witnesses use a small portable logic and affine integer certificates with hard limits: 32 parameters, 512 terms, depth 16 and 128 steps per derivation. Both compilers (a Rust bootstrap and a self-hosted Truss compiler) read the same format, and Lean theorems audit the replay rules (same source).
- **Packages and evidence.** Separate identities exist for the release, the source and evidence pins, the public theorem, the proof subject, the native realization and a validation receipt. Published evidence must replay from a cold cache with dependency proof search disabled ([packages-and-evidence.md](https://github.com/finiteloop/truss/blob/main/docs/compiler/packages-and-evidence.md)). The proof text format (`truss-proof-v1`) is canonical and sorted, and each witness is identified by its SHA-256 hash (same source).
- **Incremental proof work.** Receipt caches, `.proof-snapshot` and `.proof-traversal` hints let builds replay prior certificates after edits. Every candidate is rechecked against the rebuilt current obligation ([toolchain reference](https://github.com/finiteloop/truss/blob/main/docs/language/reference-toolchain.md)).
- **Agent workflow.** The repo ships `AGENTS.md` and a package-authoring skill: check with the smallest relevant test, run `truss proof update` when claims change, and replay on both compilers before publishing ([SKILL.md](https://github.com/finiteloop/truss/blob/main/skills/truss-package-author/SKILL.md)). Tests can expect a specific proof diagnostic, for example `forged-count reject proof.assertion` ([ch. 12](https://github.com/finiteloop/truss/blob/main/docs/language/12-testing.md)).
- **End-to-end trust.** Self-hosting reaches a fixed point (C2 and C3 byte-identical). Rust checks and Lean audits cover selected linked code and checker rules, and trust in the host and uncovered lowering remains a premise ([compiler README](https://github.com/finiteloop/truss/blob/main/docs/compiler/README.md)).

### Evidence
There are no published LLM pass rates for Truss. The standard library is the existence proof: contracts for stable sort, streaming SHA-256, HTTP framing, ZIP extraction, JSON escapes and CRC-32 ([README](https://github.com/finiteloop/truss/blob/main/README.md)). The author calls it a prototype meant to start a conversation (same source).

### Implications
Truss is the most complete design built on the premise that proof search is expensive and checking is cheap, so search should happen once at the package author. It is also a direct application of proof-carrying code to dependencies. Open questions it does not answer: whether agents can write its invariants at acceptable cost, how the 128-step witness bound limits what can be proved, and whether a human can audit contracts faster than code.

---

## 5. Reference semantics and differential checking

### Mechanism
Keep a simple, obviously-correct reference implementation as the executable spec and check optimized code against it, by bitwise tests or by translation validation.

### Evidence
- Edward Yang argues that PyTorch is both the reference language and the production language. Kernel DSL code and LLM-generated forward/backward code are checked for equivalence against plain PyTorch, and he describes such reference code as "a pretty good executable spec" ([PyTorch devlog, Jul 2026](https://docs.pytorch.org/devlogs/compiler/2026-07-25-pytorch-a-reference-language/)). The post has no quantitative results (same source).
- Theorem's zlib proof includes an `agrees` theorem: the plain build matches each sanitizer build's observable behavior ([Theorem](https://theorem.dev/blog/proving-zlib/)). Anthropic reports a Rust Python interpreter matching CPython on 99.95% of 1.7M random programs ([Anthropic](https://www.anthropic.com/research/formal-verification)).

### Implications
Equivalence to a reference is a spec humans can read: the reference *is* the spec. An agent-native language could make reference/optimized pairs a first-class construct, with the checker proving or testing their equivalence. This also answers the PyTorch objection: the reference can stay in the incumbent language.

---

## 6. Content-addressed code

### Mechanism
In Unison, "each Unison definition is identified by a hash of its syntax tree" ([Unison docs](https://www.unison-lang.org/docs/the-big-idea/)). Names are metadata, so renames are instant and conflict-free. Typechecked results are cached permanently ("no builds"), and different versions of a definition coexist without dependency conflicts (same source). UCM has shipped an MCP server for agents since Aug 2025, offering typechecking, Unison Share search and project inspection ([Unison MCP docs](https://www.unison-lang.org/docs/usage-topics/mcp-setup)). Truss applies a related idea to evidence: proof subjects and witnesses are hash-identified, so an edit invalidates exactly the dependent claims ([packages-and-evidence.md](https://github.com/finiteloop/truss/blob/main/docs/compiler/packages-and-evidence.md)). Roc packages must declare the identical platform version *and content hash* ([Roc platforms](https://www.roc-lang.org/platforms)).

### Evidence
No study measures LLM performance on Unison. A related risk is measured: code LLMs hallucinate package names at least 5.2% of the time (commercial models) and 21.7% (open models), with 205,474 unique fake names ([USENIX Security 2025, arXiv 2406.10279](https://arxiv.org/abs/2406.10279)). Hash-pinned dependencies close that attack surface.

### Implications
For agents, content addressing offers (a) exact cache keys for incremental verification, meaning proofs are re-checked only for changed hashes, (b) a slopsquatting defense, and (c) many agents editing in parallel without merge conflicts on names. The cost is a non-file codebase that LLMs have rarely seen. The MCP server is Unison's answer.

---

## 7. Effects, capabilities and blast radius

### Mechanism
- **Typed effect rows (Koka).** A function's type lists its effects. One with none is `total`, and partiality (`exn`) and divergence (`div`) are tracked effects ([Koka book](https://koka-lang.github.io/koka/doc/book.html)). **OCaml 5** has effect handlers, but they are not tracked in types: an unhandled effect raises `Effect.Unhandled` at run time ([OCaml manual](https://ocaml.org/manual/5.3/effects.html)).
- **Effects as platforms (Roc).** The standard library has no I/O. Every app runs on exactly one platform that supplies all I/O primitives (and foreign calls), so a browser platform can omit file I/O and a "safe scripting" platform can prompt before filesystem access ([Roc platforms](https://www.roc-lang.org/platforms)).
- **Capability values (Austral).** Linear capability types descend from a `RootCapability`, explicitly to counter supply-chain attacks hidden in transitive dependencies ([Austral spec](https://austral-lang.org/spec/spec.html)). **Runtime capabilities:** Deno has "no access to I/O by default" ([Deno docs](https://docs.deno.com/runtime/fundamentals/security/)). WASI modules start with no ambient authority ([wasi.dev](https://wasi.dev/)).
- **Agent-oriented effect systems.** Vera is pure by default and requires `effects(<Http, Inference>)` in signatures, so a caller without `<Inference>` cannot call an LLM ([Vera](https://github.com/aallan/vera)). Quasar separates internal logic from effectful tool calls to enable access control with batched approvals, auto-parallelization and conformal uncertainty ([arXiv 2506.12202](https://arxiv.org/abs/2506.12202)). Pel puts capability control in the syntax rather than in a sandbox (paper only) ([arXiv 2505.13453](https://arxiv.org/abs/2505.13453)). Truss declares effects per borrowed parameter ([ch. 8](https://github.com/finiteloop/truss/blob/main/docs/language/08-effects-and-host-interfaces.md)).

### Evidence
No benchmark measures whether effect typing improves LLM correctness. The case is about **reviewability and blast radius**: a reviewer, human or agent, can bound what a change can do from its signature diff.

### Implications
Treat effects as a machine-checked summary of reach for verifiers: "this diff adds `Net`" is a one-line review signal. Roc-style platform restriction and capability passing limit the damage from hallucinated or malicious dependencies. Untyped handlers (OCaml 5) give the control-flow power without the review benefit.

---

## 8. Small, explicit surfaces

### Mechanism
- **Gleam** promises to "always be a small and cohesive language" with no metaprogramming ([Gleam FAQ](https://gleam.run/frequently-asked-questions/)).
- **Zig** has no hidden control flow, no hidden memory allocations, no preprocessor and no macros, and uses `comptime` for generics and compile-time evaluation ([Zig overview](https://ziglang.org/learn/overview/)).
- **Vera** drops variable names entirely (`@Int.0` is the most recent Int binding). It cites evidence that models are especially prone to naming errors ([Vera](https://github.com/aallan/vera)).
- **MoonBit** argues that a flatter layout lets programmers and LLMs "develop their programs linearly" ([MoonBit](https://www.moonbitlang.com/blog/ai-coding)).
- **Mojo** is Python-like, open source and semver-stable since 1.0 ([Mojo FAQ](https://docs.modular.com/mojo/faq/)). It ships official agent skills so agents "avoid conventions that don't match current Mojo" ([Modular skills](https://docs.modular.com/mojo/tools/skills)).

### Evidence
MojoBench reports frontier models emitting Python when asked for Mojo, and a Mojo-specific model improving 30–35% over GPT-4o and Claude 3.5 ([NAACL Findings 2025](https://aclanthology.org/2025.findings-naacl.230)). Python-like syntax over a different semantics invites "language confusion". No controlled study isolates surface size.

### Implications
A small grammar helps constrained decoding and fits a full spec in a skill file. Explicitness (allocators, effects, no hidden control flow) makes local reasoning sound. A syntax too close to a popular language may *pull* models toward the popular language's semantics.

---

## 9. New languages explicitly targeting LLM or agent authorship (verified to exist)

| Project | Mechanism | Evidence |
|---|---|---|
| Truss (2026) | Contracts, providers, shipped proofs, effects, ownership | None on LLMs. Prototype ([repo](https://github.com/finiteloop/truss)) |
| Vera (2026) | No names, mandatory contracts, SMT, typed effects, instructional errors, WASM | VeraBench below ([repo](https://github.com/aallan/vera)) |
| Aver | "programming language for auditable AI-written code" | 92.4% on the VeraBench zero-data comparison ([repo](https://github.com/jasisz/aver)) |
| AILANG | Language for AI reasoning | 96.8% on the same comparison ([repo](https://github.com/sunholo-data/ailang)) |
| Mochi (2025) | Small embeddable language "designed for agents, data, and AI" | None found ([repo](https://github.com/mochilang/mochi)) |
| MoonBit (2022–) | AI-native toolchain, type-aware sampler | Self-reported ([blog](https://www.moonbitlang.com/blog/ai-coding)) |
| Quasar (COLM 2026) | Language for LLM "code actions" with effect tracking | Paper ([arXiv 2506.12202](https://arxiv.org/abs/2506.12202)) |
| Pel (2025) | Lisp-like agent orchestration, syntax-level capabilities | Paper only, no implementation found ([arXiv 2505.13453](https://arxiv.org/abs/2505.13453)) |

I could not verify "Magic/Kai" as a language, or a dedicated agent-authoring *language* from Microsoft or Google. Microsoft's relevant work is verification tooling: AutoVerus, VeruSAGE and RustAssistant.

---

## 10. The training-data tax

### Evidence
- **Volume tracks performance.** The Stack has about 64 GB of Python against about 1 GB of OCaml and 0.5 GB of Racket. StarCoderBase-15B scores 30.6 pass@1 on Python against OCaml 6.9, Racket 11.8, R 10.2, Julia 21.1 and Lua 26.6 ([MultiPL-T, arXiv 2308.09895](https://arxiv.org/html/2308.09895v6)).
- **Synthetic data closes much of the gap.** MultiPL-T translates Python to the target language and keeps only test-validated output. Results: OCaml 6.9 → 19.9 and Racket 11.8 → 21.0 at 15B, and CodeLlama-70B Racket 21.9 → 33.1 (same source). AlphaVerus bootstraps Verus, which had "fewer than 10 public repositories", from Dafny ([arXiv 2412.06176](https://arxiv.org/html/2412.06176)). VeruSyn synthesized 6.9M verified Verus programs for fine-tuning ([arXiv 2602.04910](https://arxiv.org/abs/2602.04910)).
- **Docs plus a feedback loop recover most of the gap in context.** On Cangjie code generation, accuracy goes zero-shot → single RAG → iterative RAG → documentation-and-execution agent: DeepSeek-V3.2 3.2% → 40.0% → 47.1% → 63.2%, Qwen3-Max 7.7% → 73.6%, and Claude Sonnet 4.5 45.2% → 81.9% ([arXiv 2602.06976](https://arxiv.org/html/2602.06976v1)). VeraBench (60 problems, single run, self-reported) gives Vera 98.7% average across 9 models with one skill file, against Python 96.7% and TypeScript 99.7%. With training exposure held at zero, Vera scored 98.2%, AILANG 96.8% and Aver 92.4% ([VeraBench](https://github.com/aallan/vera-bench)). The authors concede the benchmark is saturating (same source).
- **But semantics lag syntax.** On PyLang, a language absent from pretraining, fine-tuned Qwen3 models trail Python by up to 19%. Frontier models pick the same algorithm 80% of the time but fail to implement it, and fine-tuning "quickly teaches syntax but fails to transfer semantic competence" ([arXiv 2605.15607](https://arxiv.org/abs/2605.15607)). Writing specs is harder than writing code to them: VeraBench "NL" mode (the model writes the contracts) ranges 87–97%, below spec-given mode for every model ([VeraBench](https://github.com/aallan/vera-bench)).
- **Default-language bias.** LLMs chose Python in 90–97% of benchmark tasks and 58% of project initializations, and never used Rust in the experiments ([arXiv 2503.17181](https://arxiv.org/abs/2503.17181)).

### Implications
For a *small, regular* language, the tax is now mostly paid at inference time: a spec in context plus compiler feedback. For languages whose difficulty is semantic (ownership, proofs), the tax persists, compounding Verus's gap behind Dafny. Design to fit in a context window, and ship a translator from Python/TS plus a verifier so synthetic data can be generated MultiPL-T-style.

---

## 11. Adversarial section: the case that agents will just keep writing Python/TypeScript

**1. The incumbents are already good enough on the metrics that matter commercially.** SWE-bench Verified, mostly Python, is saturated at 97.00% (Claude Opus 5, Sep 2026), and Vals.ai stopped running it ([Vals.ai](https://www.vals.ai/benchmarks/swe_bench_verified)). On VeraBench, TypeScript scores 100% for 8 of 9 models ([VeraBench](https://github.com/aallan/vera-bench)). A new language has to win on something other than pass rates.

**2. Gradual typing already captures the cheapest, biggest gain.** If 94% of LLM compile errors are type errors ([Octoverse](https://github.blog/news-insights/octoverse/octoverse-a-new-developer-joins-github-every-second-as-ai-leads-typescript-to-1/)) and type-constrained decoding works on TypeScript ([arXiv 2504.09246](https://arxiv.org/abs/2504.09246)), TypeScript delivers most of the benefit with zero adoption cost. The market moved this way: TypeScript became GitHub's #1 language in August 2025 with 2,636,006 monthly contributors (+66.6% YoY), and GitHub partly credits typed languages making agent-assisted coding more reliable (same Octoverse source).

**3. The training-data and ecosystem moat compounds.** Models default to Python 90–97% of the time ([arXiv 2503.17181](https://arxiv.org/abs/2503.17181)). New-language code generation "typically collapses" without docs ([arXiv 2602.06976](https://arxiv.org/abs/2602.06976)), and semantic competence does not transfer via fine-tuning ([arXiv 2605.15607](https://arxiv.org/abs/2605.15607)). Every library a new language lacks is something the agent must write *and* verify.

**4. Verification is already reaching existing languages, at the binary level.** The largest verification result to date proved properties of *C libraries' compiled binaries*, with specs derived from existing fuzz harnesses ([Anthropic](https://www.anthropic.com/research/formal-verification)). zlib was verified without rewriting it ([Theorem](https://theorem.dev/blog/proving-zlib/)). PyTorch's answer to agents is to keep Python as the reference language and check generated code against it ([PyTorch devlog](https://docs.pytorch.org/devlogs/compiler/2026-07-25-pytorch-a-reference-language/)). If proofs can attach to *any* binary, the language matters less.

**5. Specs cost a lot, and agents are bad at the hard part.** seL4 took about 2 person-years to implement and about 20 to verify ([Anthropic](https://www.anthropic.com/research/formal-verification)). LLM proof success is 4.9% on Verina ([arXiv 2505.23135](https://arxiv.org/abs/2505.23135)). Real Verus systems proofs average $13.65 per task, rising to ~$96 on the hardest no-lemma project ([arXiv 2512.18436](https://arxiv.org/abs/2512.18436)). Compositional specs collapse ([arXiv 2509.23061](https://arxiv.org/abs/2509.23061)). Proofs take "hundreds of millions of tokens" ([Anthropic](https://www.anthropic.com/research/formal-verification)).

**6. The spec can be wrong, so verification moves the bug rather than removing it.** In three verified distributed systems, 16 bugs were found, all at the interface between verified and unverified components or in their assumptions. Two were in specifications and none in the verified protocols ([Fonseca et al., EuroSys 2017](https://www.cs.purdue.edu/homes/pfonseca//papers/eurosys2017-dsbugs.pdf); [summary](https://blog.acolyer.org/2017/05/29/an-empirical-study-on-the-correctness-of-formally-verified-distributed-systems/)). LLM-written postconditions discriminated only 9–12% of Defects4J bugs ([nl2postcond, arXiv 2310.01831](https://arxiv.org/abs/2310.01831)). Anthropic notes that specs can diverge from reality and that patches risk reward hacking ([Anthropic](https://www.anthropic.com/research/formal-verification)). AlphaVerus needed an explicit filter for misaligned specs ([arXiv 2412.06176](https://arxiv.org/abs/2412.06176)).

**7. Tests plus LLM review are cheap and improving.** Anthropic's Rust interpreter result (99.95% CPython agreement on 1.7M random programs) was differential testing, not proof ([Anthropic](https://www.anthropic.com/research/formal-verification)).

**Where the steelman is weakest.** (a) Generic theorems (no-crash, round-trip, equivalence) avoid most bespoke spec writing and need almost no human review of proof code ([Theorem](https://theorem.dev/blog/simple-theorems-are-enough/)). (b) Binary-level proofs are enormous (~600K lines each) and tied to one ISA, libc and threading model. A language that carries effects, ownership and contracts in source could make the same guarantees far cheaper and more portable, which is Truss's bet. (c) The in-context results suggest the data moat is lower for small languages than it was for humans.

---

## 12. Candidate measurable criteria

| # | Criterion | How to measure |
|---|---|---|
| 1 | **Cold-start learnability** | Pass@1 on a fixed task set (e.g. a VeraBench- or MultiPL-E-style port) with *only* the language guide in context, across 3+ model families. Report the gap to Python/TS on the same tasks. |
| 2 | **Repair convergence** | Median compile-check-fix iterations and tokens to reach a green build from a seeded error corpus. Report the share of diagnostics with a machine-applicable fix (Rust-style applicability). |
| 3 | **Diagnostic actionability** | Share of errors with a stable code, exact span, failed goal and counterexample or facts. Ablate: strip each field and measure the drop in repair success. |
| 4 | **Verification automation** | Share of obligations discharged with zero user-written proof text. On aligned tasks (AlgoVeri-style), compare pass rates with Dafny, Verus and Lean. |
| 5 | **Verification cost** | Dollars, tokens and wall-clock per verified function or proof task (VeruSAGE-style). Compare check time against search time for the same evidence, to test Truss's "order of magnitude" claim. |
| 6 | **Compositional scaling** | Pass rate as a function of the number of interacting functions (DafnyComp-style). Plot the slope. |
| 7 | **Spec adequacy** | Mutation score of specs: fraction of seeded implementation bugs that the spec rejects. Also nl2postcond-style bug discrimination on real bug datasets. |
| 8 | **Escape-hatch rate** | Frequency of `unsafe`, `assume`, `admit`, casts or runtime-check fallbacks in agent output under pressure (AdaTrans-style). |
| 9 | **Review compression** | Time for a human (or held-out agent) to correctly accept or reject a diff from signature, effect and contract changes alone, versus from full code. Score precision and recall on seeded malicious or buggy diffs. |
| 10 | **Blast-radius bound** | Share of functions with fully declared effects or capabilities. Check whether a dependency can perform I/O it did not declare (red-team with planted malicious packages). |
| 11 | **Incrementality** | Re-check time and proportion of proofs replayed versus re-searched after a one-line edit (content-addressed and receipt caches). |
| 12 | **Synthetic-data generability** | Yield of validated programs per 1,000 translation attempts from Python/TS (MultiPL-T-style), and the fine-tuning gain it buys. |
| 13 | **Trusted-base size** | Lines of code in kernel, checker and host premises that must be trusted. Report whether independent checkers agree (Truss's two compilers plus Lean audits). |
