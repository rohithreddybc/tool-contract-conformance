# REFERENCES.md — Sources consulted

Every entry records where it came from. Venue and year for anything entering the paper's bibliography must still be confirmed against Scopus or the publisher page before submission; entries marked **venue unconfirmed** have not had that pass. As of 2026-08-21 every entry below has had the pass (closes PAPER-OUTLINE.md item X4); entries now carry **confirmed**, **corrected**, or **confirmed preprint-only** status inline.

Source key: **AX** = arXiv direct fetch, **CO** = Consensus connector, **SC** = Scopus (browser), **PB** = publisher/official-program page (direct fetch, non-Scopus).

**2026-08-21 venue-confirmation pass.** The Consensus connector returned "connection invalidated" on every call earlier this session (needs the user to reconnect it) — Consensus results in the tables above are unchanged from the prior pass. Per the standing rule the check fell back to Scopus (browser, logged-in session reached successfully, no login wall) for every entry, then to publisher/official-program pages where Scopus had no record. Scopus was queried by exact DOI (`DOI(...)` in Advanced Search) for the 15 SE/metamorphic-testing entries and by title for the 5 prior-work entries. **Reconnected later the same day** — see the Gap sweep table's rows 7–11 (marked **CO**) and the "Consensus usage note" section at the end of this file for the rerun.

## Prior work positioned against (Day 1 gate)

| Key | Title | Authors | Year | Venue | Source | URL |
|---|---|---|---|---|---|---|
| toolveritas26 | Benchmarking the Benchmarks: A Validity Audit of Tool-Calling Evaluation | Bhat, Vaghasiya, Mohsin, Aali | 2026-06-30 | arXiv cs.SE, **confirmed preprint-only** — 0 Scopus results for title (2026-08-21), no Comments/Journal-ref field on arXiv page | AX, SC | https://arxiv.org/abs/2607.02577 |
| benchguard26 | BenchGuard: Who Guards the Benchmarks? Automated Auditing of LLM Agent Benchmarks | Tu, Wang, Lu, Huang, Qu, Mostafavi | 2026-04-27 | **CONFIRMED: COLM 2026** — listed verbatim on the official COLM 2026 accepted-papers page (colm.eventhosts.cc/Conferences/2026/AcceptedPapers, one of 856 accepted entries, matching title and author list exactly, checked 2026-08-21). Not yet in Scopus (0 results by title; COLM proceedings are not Scopus-indexed as of this date) | AX, PB | https://arxiv.org/abs/2604.24955 |
| aba26 | Automated Benchmark Auditing for AI Agents and Large Language Models | Wang, Bianchi, Zhu, Nie, Kwon, Dhingra, Zou | 2026-05-25 (v2 05-26) | arXiv, **confirmed preprint-only** — 0 Scopus results for title (2026-08-21), no Comments/Journal-ref field on arXiv page | AX, SC | https://arxiv.org/abs/2605.26079 |
| toolgate26 | ToolGate: Contract-Grounded and Verified Tool Execution for LLMs | Liu, Peng, Cao, Wang, Deng, Chen, Yin, Zhang | 2026-01-08 | arXiv, **confirmed preprint-only** — Scopus title search returns only 2 unrelated papers matched on incidental keyword overlap, not this work; arXiv Comments field reads "First version of ToolGate" (no acceptance claim) | AX, SC | https://arxiv.org/abs/2601.04688 |
| safeaudit26 | Who Tests the Testers? Systematic Enumeration and Coverage Audit of LLM Agent Tool Call Safety | Chen, Yan, Zhang, Zhang | 2026-03-18 (v2 08-15) | arXiv, **confirmed preprint-only** — 0 Scopus results for title (2026-08-21), no Comments/Journal-ref field on arXiv page | AX, SC | https://arxiv.org/abs/2603.18245 |

## Contract and conformance-testing literature (must cite; establishes we did not invent contracts)

| Key | Title | Authors | Year | Venue | Source | DOI |
|---|---|---|---|---|---|---|
| contract26 | Efficient Bug Detection by Inferring Implicit API Contract of Pointer State Transition | Deng, Ma, Gao, Sun | 2026 | IEEE DSN 2026 — **confirmed**, Scopus DOI match, exact title/authors/venue | CO, SC | 10.1109/dsn69566.2026.00035 |
| icepick26 | Systematic API Testing Through Model Checking and Executable Contracts | Ribeiro, Mamede, Ferreira | 2026 | IEEE ICST 2026 — **confirmed**, Scopus DOI match, exact title/authors/venue | CO, SC | 10.1109/icst69053.2026.00060 |
| agora25 | Test Oracle Generation for REST APIs | Alonso, Ernst, Segura, Ruiz-Cortés | 2025 | ACM TOSEM, 35(1), art. 19 — **confirmed**, Scopus DOI match | CO, SC | 10.1145/3726524 |
| abc26 | Agent Behavioral Contracts: Formal Specification and Runtime Enforcement for Reliable Autonomous AI Agents | Bhardwaj | 2026 | **preprint, not peer-reviewed** — DOI resolves to a Zenodo deposit (not arXiv); cross-referenced by arXiv:2602.22302, same title, whose Comments field reads "Also available on Zenodo: DOI https://doi.org/10.5281/zenodo.18775393". 0 Scopus results | CO, AX | 10.5281/zenodo.18775393 |
| jcontractor05 | jContractor: Introducing Design-by-Contract to Java Using Reflective Bytecode Instrumentation | Karaorman, Abercrombie | 2005 | Formal Methods in System Design, 27(3 spec. iss.) — **confirmed**, Scopus DOI match | CO, SC | 10.1007/s10703-005-3400-1 |
| jass01 | Jass — Java with Assertions | Bartetzko, Fischer, Möller, Wehrheim | 2001 | ENTCS, 55(2) — **confirmed**, Scopus DOI match | CO, SC | 10.1016/s1571-0661(04)00247-6 |
| frames25 | Enhancing Design-by-Contract with Frame Specifications | Cheon et al. | 2025 | **ICSOFT 2025** (Proc. 20th Intl. Conf. on Software Technologies, SCITEPRESS) — **corrected from "—"**; not in Scopus, confirmed via publisher page at scitepress.org (DOI resolves there) | CO, PB | 10.5220/0013578400003964 |
| dlcontract23 | Design by Contract for Deep Learning APIs | Ahmed, Cruz, Imtiaz, Khairunnesa, Rajan | 2023 | ESEC/FSE 2023 — **confirmed**, Scopus DOI match | CO, SC | 10.1145/3611643.3616247 |
| cogent23 | An Active Learning Approach to Synthesizing Program Contracts | Ghosal, Jonsson, Rümmer | 2023 | **Springer LNCS vol. 14323** (conference paper) — **corrected from "—"**; confirmed via Scopus DOI match; specific host conference not independently identified | CO, SC | 10.1007/978-3-031-47115-5_8 |

## Data quality and provenance literature (§I venue-bridge citations, added 2026-08-30)

Added to strengthen §I's data-quality framing paragraph for the IEEE BigData Intelligent Data Mining special session (per `EXTERNAL-VERIFICATION.md` Task 3, the session's 34-topic CFP names nothing about benchmark quality, evaluation methodology, or reproducibility, so the paper's fit rested on an uncited claim). All three confirmed via the Consensus connector (tool `mcp__3e9661f8-0c32-46d8-9a53-dcee9d411a4b__search`, which indexes Scopus among other sources) on 2026-08-30, cross-checked against independent WebSearch hits resolving to the publisher's own page (Taylor & Francis for JMIS, Springer for the ICDT proceedings, ACM DL for SIGMOD Record); full Scopus advanced search (DOI query) was unreachable this session — the logged-in browser session had only "Scopus Preview" access (author/source search, no document search by DOI/title) — so Consensus, which CLAUDE.md lists as the first-choice connector, is the source of record here, not a fallback.

| Key | Title | Authors | Year | Venue | Source | DOI |
|---|---|---|---|---|---|---|
| wangstrong96 | Beyond Accuracy: What Data Quality Means to Data Consumers | Wang, Strong | 1996 | Journal of Management Information Systems, 12(4), pp. 5-33 — **confirmed**, Consensus DOI match (4967 citations), cross-checked against the Taylor & Francis abstract page | CO, WS | 10.1080/07421222.1996.11518099 |
| bunemantan01 | Why and Where: A Characterization of Data Provenance | Buneman, Khanna, Tan | 2001 | ICDT 2001 (LNCS 1973, pp. 316-330), Springer — **confirmed**, cross-checked against dblp, the Springer chapter page, and ACM DL's ICDT 2001 proceedings entry (DOI 10.5555/645504.656274); the exact paper did not surface as its own row in the Consensus query (a same-authors 2000 abstract, DOI 10.1007/3-540-45033-5_12, confirms the joint Buneman/Khanna/Tan authorship and the why/where distinction instead) | WS, AX | 10.1007/3-540-44503-X_20 |
| simmhanplale05 | A Survey of Data Provenance in e-Science | Simmhan, Plale, Gannon | 2005 | ACM SIGMOD Record, 34(3), pp. 31-36 — **confirmed**, Consensus DOI match (1370 citations), cross-checked against the ACM DL page | CO, WS | 10.1145/1084805.1084812 |

`wangstrong96` supplies the data-quality-dimensions vocabulary (a data product's quality is judged against its consumers' use, here: leaderboards and model-selection decisions); `bunemantan01` and `simmhanplale05` supply the provenance/lineage vocabulary for the paper's core move — tracing which recorded verdicts depend on state a defective tool produced is a why/where-provenance dependency analysis applied to a benchmark's tool layer instead of a database query.

`frames25` matters more than its obscurity suggests: frame conditions — which parts of state a call may modify — are exactly the formal device our Partial Effect and Invariant Break classes rest on. `cogent23` synthesizes contracts for *mutators* of stateful modules in terms of *observers*, which is structurally what our adapter does.

## Metamorphic and stateful API testing (our detectors are metamorphic relations in all but name)

| Key | Title | Authors | Year | Venue | Source | DOI |
|---|---|---|---|---|---|---|
| segura18 | Metamorphic Testing of RESTful Web APIs | Segura, Parejo, Troya, Ruiz-Cortés | 2018 | IEEE TSE, 44(11) — **confirmed**, Scopus DOI match | CO, SC | 10.1109/tse.2017.2764464 |
| segura16 | A Survey on Metamorphic Testing | Segura, Fraser, Sanchez, Ruiz-Cortés | 2016 | IEEE TSE, 42(9) — **confirmed**, Scopus DOI match | CO, SC | 10.1109/tse.2016.2532875 |
| chen18 | Metamorphic testing: A review of challenges and opportunities | Chen, Kuo, Liu, ..., Tse, Zhou | **2019** (corrected from 2018) | ACM Computing Surveys, 51(1), art. 4 — **year and title corrected**: Scopus DOI match resolves to 2019, not 2018, and the actual title is "Metamorphic testing: A review of challenges and opportunities" (the printed title was a paraphrase) | CO, SC | 10.1145/3143561 |
| restler19 | RESTler: Stateful REST API Fuzzing | Atlidakis, Godefroid, Polishchuk | 2019 | ICSE 2019 — **confirmed**, Scopus DOI match | CO, SC | 10.1109/icse.2019.00083 |
| godefroid20 | Differential regression testing for REST APIs | Godefroid, Lehmann, Polishchuk | 2020 | ISSTA 2020 — **confirmed**, Scopus DOI match | CO, SC | 10.1145/3395363.3397374 |
| armeta26 | Multi-Agent LLM-based Metamorphic Testing for REST APIs | Khan, Mughees, Sudheerbabu, Ahmad, Truscan | 2026 | **IEEE COMPSAC 2026, AAI symposium, full paper #6354** — **corrected from "arXiv"**: confirmed independently in the official COMPSAC 2026 program PDF (ieeecompsac.computer.org, session listing "AAI - Full - 6354 - Multi-Agent LLM-based Metamorphic Testing for REST APIs - Shehroz Khan, Abdullah Mughees, Gaadha Sudheerbabu, Tanwir Ahmad and Dragos Truscan"), corroborating the arXiv Comments field's self-reported acceptance claim | CO, PB | 10.48550/arxiv.2605.28321 |

## Gap sweep (2026-08-21) — anything Day 1 missed

Consensus was unreachable during the first pass this session (connector invalidated), so that first pass ran on WebSearch/WebFetch plus targeted Scopus keyword queries rather than the Consensus connector, and rows 1–6 plus the background row below are its output (marked **WS**). **The Consensus connector was reconnected later on 2026-08-21 and this sweep was then rerun through it**, six angles, no year/domain/study-type filters: (1) tool/environment-layer auditing of agent benchmarks; (2) simulator/mock fidelity; (3) test oracles and metamorphic relations over stateful side effects; (4) contract-based testing/runtime verification of LLM/agent tool interfaces; (5) construct/measurement validity for ML and agent benchmarks; (6) any work naming "phantom effect," "no-op side effect," "unimplemented-but-successful operation," or success signals decoupled from state change. Rows 7–11 and the second background row are new hits from that rerun (marked **CO**). No metadata conflicts arose between the Consensus rerun and the earlier WS/Scopus passes — the two sweeps returned disjoint paper sets rather than disagreeing on the same papers.

No hit — from either pass — forces a narrowing of the core claim — the interface→implementation→state-transition contract gap over benchmark tool bodies is still unoccupied. Angle 6 again returned no paper using "phantom effect" or equivalent as a named defect class for tool/API side effects; the nearest terminology collision is row 11 below (security literature, "effect forgery"), which is a different field's word for a different concern (adversarial contract tampering, not benign implementation-contract divergence). Two hits from the WS pass and two from the Consensus pass should be cited; the rest are optional supporting or disposal context.

| Priority | Src | Work | What it is | Why it matters | What it forces |
|---|---|---|---|---|---|
| 1 (must cite) | WS | "Measuring what Matters: Construct Validity in Large Language Model Benchmarks," NeurIPS 2025 Datasets & Benchmarks Track, arXiv:2511.04703 | 29 expert reviewers, systematic review of 445 LLM benchmarks from NeurIPS/ICML/ACL-family venues 2018–2024; finds pervasive failure to map test items to well-defined capability constructs | Task-level construct validity, not tool-implementation auditing — doesn't compete with our claim. But it is exactly the literature a reviewer primed by the author's construct-validity rejection would invoke | Add one framing sentence distinguishing our mechanistic, deterministic re-execution evidence (a tool either honors its declared contract on a given call or it doesn't) from the construct-mapping judgment calls this survey diagnoses as failure-prone. Cite in the related-work/validity framing, not as a competitor |
| 2 (must cite/dispose) | WS | "Characterizing Faults in Agentic AI: A Taxonomy of Types, Symptoms, and Root Causes," arXiv:2603.06847 | 34-fault taxonomy mined from 13,602 GitHub issues/PRs across 40 agent-framework repos via grounded theory, validated with 145 practitioners. One category, "Tool Invocation," is defined as covering "violations of API contracts, unsupported operations, mismatches between expected and supplied parameters" | Direct terminology collision ("violations of API contracts") with our framing, but the taxonomy is mined from agent-side invocation faults in deployed frameworks/issue trackers — not from auditing benchmark tool implementations against their own declared contracts. Same shape of near-miss as Tool-Veritas's "implementation-specification mismatch," which GATE.md already had to dispose of | One disposal sentence in related work: this taxonomy characterizes how agents misuse tools in production frameworks (empirical, issue-tracker-derived); ours characterizes how benchmark tools misrepresent their own declared behavior (source-level, contract-derived). No overlap in the six defect classes checked directly against its category list |
| 3 (optional, supports the gap claim) | WS | "Auditing Reward Hackability in Code RL Training Environments" (arXiv:2606.16062); "UTBoost" (ACL 2025, SWE-bench test-oracle hardening); "What's in a Benchmark? The Case of SWE-Bench in Automated Program Repair" (arXiv:2602.04449) | All three audit the grader/test-suite layer of code-RL and SWE-bench-style benchmarks — weak oracles that accept incorrect patches — via black-box output testing, not source-code audit | Same shape as BenchGuard/ABA/Tool-Veritas: another well-populated example of the evaluation layer being audited while the tool/environment implementation layer beneath it is not | Optional: cite as further evidence the pattern (grader audited, tool layer untouched) recurs outside the agent-benchmark literature GATE.md already covered. No claim change |
| 4 (optional) | WS | "Stop Comparing LLM Agents Without Disclosing the Harness" (arXiv:2605.23950) | Argues harness/scaffold choice is often a stronger determinant of measured agent performance than the underlying model (the "Binding Constraint Thesis") | Orthogonal concern: harness comparability across papers, not per-tool contract conformance within one harness | None; one-line "orthogonal concern" note if a reviewer raises it |
| 5 (optional) | WS | "EnvSimBench" (arXiv:2605.07247); "RealUserSim" (arXiv:2605.20204) | Benchmark and evaluate the fidelity of LLM-*generated* environment/user simulation (does a model accurately predict state transitions or user behavior) | Different simulation paradigm — generative/LLM-as-simulator fidelity, not scripted/coded benchmark-harness tool correctness | None; one distinguishing sentence if the paper discusses "simulated environments" broadly |
| 6 (optional) | WS | "Beyond Function Calling: Benchmarking Tool-Using Agents under Tool-Environment Unreliability" / ToolBench-X (arXiv:2606.25819) | Injects five synthetic hazard types (Specification Drift, Invocation Error, Execution Failure, Output Drift, Cross-source Conflict) into otherwise-functional tools to test agent recovery, not to discover latent implementation bugs | Confirms the field treats tool unreliability as something to inject and test resilience against, not something to audit for and find in situ — reinforces rather than threatens the gap claim | None |
| 7 (should cite — closest hit of the Consensus rerun) | CO | "LiveClawBench: Benchmarking LLM Agents on Complex, Real-World Assistant Tasks," arXiv:2604.13072 | Names, as its own motivating problem, that existing agent-benchmark mocks are "reduced to endpoint-level stubs that remove sessions, artifacts, state transitions, and downstream side effects," and builds "reproducible full-stack mock applications that preserve stateful execution semantics" as the fix | Closest hit across all six angles to our claim: it identifies state-transition/side-effect loss in benchmark tool mocks as a real failure mode. But it treats this prospectively — build better mocks — never retrospectively auditing already-published benchmarks' existing tool bodies against their own declared contracts, and has no defect taxonomy or mutation-validated detector | Must cite and distinguish explicitly: LiveClawBench engineers new mocks to avoid the fidelity loss; we audit existing, already-published tool implementations (MedAgentBench, tau2-bench) for where that fidelity loss already occurred, with six named defect classes and detectors validated against injected ground truth. Strongest available evidence that the community recognizes the *symptom* without yet building the *audit* |
| 8 (should cite/dispose) | CO | "ToolFuzz - Automated Agent Tool Testing," arXiv:2503.04479 | First automated method for testing agent tool *documentation*: generates natural-language queries to find (1) inputs causing tool runtime errors and (2) inputs causing incorrect agent responses, on 32 LangChain tools + 35 custom tools; finds tools are commonly under/over/ill-specified | Nearest engineering neighbor found in any angle: it tests whether a tool's behavior matches what its documentation promises, which is the same *shape* of check as ours | One disposal sentence: ToolFuzz's oracle is agent-response correctness given the documentation as ground truth, applied to production LangChain tools; ours is implementation-vs-declared-contract for a benchmark's own simulated tool body, with state-transition side effects (not just responses) as the observable, and does not trust the documentation as correct — the documentation is exactly what we check the implementation against, and either can be at fault |
| 9 (optional/dispose) | CO | "Contract2Tool: Learning Preconditions and Effects for Reliable Tool-Augmented LLM Agents," arXiv:2606.07904; "ContractBench: Can LLM Agents Preserve Observation Contracts?," arXiv:2605.17281 | Contract2Tool infers tool preconditions/effects from docs and traces, evaluated against gold preconditions/effects, for agent-side causal tool filtering. ContractBench tests whether *agents* preserve observation contracts (byte/temporal integrity of artifacts like session tokens) across a pipeline, on 33 tasks / 38 models | Same pattern GATE.md already resolved for ToolGate and ABC: both treat the tool's contract as trusted ground truth and put the *agent* under test (Contract2Tool: does the agent pick the right tool given a contract; ContractBench: does the agent preserve an artifact's contract). Neither asks whether the tool implementation honors its own declared contract | One shared disposal sentence, extending the ToolGate/ABC line already in GATE.md §2: contract-as-trusted-input recurs across this whole sub-literature; we are the only one inverting it to test the contract against the implementation |
| 10 (must cite/dispose, touches an audited artifact) | CO | "Establishing Best Practices for Building Rigorous Agentic Benchmarks" (Agentic Benchmark Checklist), arXiv:2507.02825 | Finds reward/task-design flaws across agent benchmarks, e.g. "tau-bench counts empty responses as successful" — a grading-layer bug, found by black-box output inspection, not source audit | Same shape as BenchGuard/ABA (task/reward layer, not tool implementation layer) — and it is the one prior audit in the whole sweep that names a defect in tau-bench, a project historically related to tau2-bench (our audited artifact) | **RESOLVED 2026-08-22, see `EXTERNAL-VERIFICATION.md` Task 1.** ABC audited the **original tau-bench** (Yao et al., arXiv:2406.12045, code at `sierra-research/tau-bench`) inside its own stated collection window "between January 2024 and March 2025" (its Table 2 sources the entry to Anthropic's Feb 2025 Claude 3.7 Sonnet announcement). tau2-bench (arXiv:2506.07982) was not released until 2025-06-09/10 — after ABC's window closed — and its own paper (§3.3) documents a different grading mechanism (assertion functions / DB check, not the substring-and-list-matching design ABC's Table 9 scores against tau-bench). `git log -S` on the repo confirms our two tau2-bench findings' code has existed unchanged since tau2-bench's first commit. No overlap: ABC's defect is ground-truth/grading-rubric (empty ground truth, gameable substring matching, Table 9 checks O.b.2/O.b.3/O.g.3); ours are tool-implementation defects in `src/tau2/domains/{telecom,airline}/tools.py`. Cite as disposal only, no deferral of novelty |
| 11 (optional, terminology collision) | CO | "The Gate Is Only as Honest as Its Contracts: ContractGuard for the Contract Layer of Risk-Aware Causal Gating," arXiv:2606.18550 | Security paper: an attacker who "forges a tool's effects" can fool a causal safety gate into exposing a dangerous tool, even without corrupting the risk label; proposes signed provenance + runtime effect verification as a defense | "Forging a tool's effects" is a striking terminology near-miss to Phantom Effect / Invariant Break, but the mechanism and threat model are unrelated — an adversary tampering with a contract registry to defeat a security gate, not a benign implementation bug making a benchmark's own tool diverge from its own declared contract | One disposal sentence if a reviewer raises it, same treatment GATE.md gave Tool-Veritas's "implementation-specification mismatch": different field, different failure mechanism, same words |
| — (background, not a hit) | WS | "Quantifying construct validity in large language model evaluations" (arXiv:2602.15532); "Beyond Static Leaderboards: Predictive Validity for the Evaluation of LLM Agents" (arXiv:2606.19704) | Statistical/latent-factor and predictive-validity methods for benchmark score interpretation | Purely inferential-statistical approaches to benchmark validity — the opposite methodological choice from this project's deliberate avoidance of inferential statistics (per the author's rejection history) | Optional contrast citation only, framed as "the statistical alternative we deliberately did not take" |
| — (background, not a hit) | CO | "AI Agents That Matter" (Kapoor, Vaithilingam et al., TMLR 2024, arXiv:2407.01502, 174 citations); "Understanding and Characterizing Mock Assertions in Unit Tests" (Zhu et al., ACM PACMSE 2025, DOI 10.1145/3715741) | The former is a widely-cited general critique of agent-benchmark evaluation practice (cost, overfitting, shortcuts) with no tool-contract angle. The latter is an empirical SE study finding mock assertions are needed because ordinary test assertions cannot observe certain side effects | Neither forces anything, but both are the kind of paper a reviewer expects to see: the former because of its citation weight in agent-benchmark critique generally, the latter because it independently supports our premise that side effects need dedicated verification beyond a call's return value | Optional background citations only — Kapoor et al. in the general related-work paragraph on agent benchmark critique; Zhu et al. as a one-line SE-methods precedent for why phantom/partial effects are invisible to naive testing |

## Gap sweep — citation keys (added 2026-08-23)

The eight gap-sweep works above (table rows 1, 2, 7, 8, 9 x2, 10, 11) are cited in `paper/main.md` by key but had no keyed bibliography row. Rows below give each a row in the same format as the tables above; "Source" carries forward the original discovery method (WS/CO) from the Gap sweep table, plus AX for the direct arXiv-page author/venue check done for this pass (2026-08-23).

| Key | Title | Authors | Year | Venue | Source | DOI |
|---|---|---|---|---|---|---|
| constructvalidity25 | Measuring what Matters: Construct Validity in Large Language Model Benchmarks | Bean, Kearns, Romanou, et al. (42 authors) | 2025 | Self-listed as NeurIPS 2025 Datasets & Benchmarks Track (Gap sweep row 1); **not yet Scopus/publisher-confirmed** | WS, AX | 10.48550/arxiv.2511.04703 |
| faulttaxonomy26 | Characterizing Faults in Agentic AI: A Taxonomy of Types, Symptoms, and Root Causes | Shah, Morovati, Rahman, Khomh | 2026 | arXiv cs.SE, preprint — venue not yet confirmed | WS, AX | 10.48550/arxiv.2603.06847 |
| liveclawbench26 | LiveClawBench: Benchmarking LLM Agents on Complex, Real-World Assistant Tasks | Long, Du, Xu, et al. (14 authors) | 2026 | arXiv, preprint — venue not yet confirmed | CO, AX | 10.48550/arxiv.2604.13072 |
| toolfuzz25 | ToolFuzz — Automated Agent Tool Testing | Milev, Balunović, Baader, Vechev | 2025 | arXiv, preprint — venue not yet confirmed | CO, AX | 10.48550/arxiv.2503.04479 |
| contract2tool26 | Contract2Tool: Learning Preconditions and Effects for Reliable Tool-Augmented LLM Agents | Babu, Iyer | 2026 | arXiv, preprint — venue not yet confirmed | CO, AX | 10.48550/arxiv.2606.07904 |
| contractbench26 | ContractBench: Can LLM Agents Preserve Observation Contracts? | Wang, He, Wang, Xing, De, Chen | 2026 | arXiv, preprint — venue not yet confirmed | CO, AX | 10.48550/arxiv.2605.17281 |
| abcchecklist25 | Establishing Best Practices for Building Rigorous Agentic Benchmarks (Agentic Benchmark Checklist) | Zhu, Jin, Pruksachatkun, et al. (25 authors) | 2025 | arXiv cs.LG, preprint — venue not yet confirmed | CO, AX | 10.48550/arxiv.2507.02825 |
| contractguard26 | The Gate Is Only as Honest as Its Contracts: ContractGuard for the Contract Layer of Risk-Aware Causal Gating | Iyer, Babu | 2026 | arXiv, preprint — venue not yet confirmed | CO, AX | 10.48550/arxiv.2606.18550 |

## Artifacts under audit

| Key | Repo | Commit | Source |
|---|---|---|---|
| medagentbench | https://github.com/stanfordmlgroup/MedAgentBench | 99260117137b09f04837a8c18d18a1107efa55ae (2025-11-21) | direct clone |
| tau2bench | https://github.com/sierra-research/tau2-bench | c3398666e6559e3a063da3fc04b5acf7f941464e (2026-08-14) | direct clone |

## Benchmark papers and published-score sources (added 2026-08-22, `EXTERNAL-VERIFICATION.md` Task 1/2)

| Key | Title | Authors | Year | Venue | Source | URL/DOI |
|---|---|---|---|---|---|---|
| taubench24 | τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains | Yao, Shinn, Razavi, Narasimhan | 2024-06-17 | arXiv cs.AI — **the benchmark ABC (arXiv:2507.02825) actually audited**, not tau2-bench; distinct repo `sierra-research/tau-bench` | AX | https://arxiv.org/abs/2406.12045 |
| tau2bench25 | $\tau^2$-Bench: Evaluating Conversational Agents in a Dual-Control Environment | Barres, Dong, Ray, Si, Narasimhan | 2025-06-09 (v1, no later version) | arXiv cs.AI, preprint — **the audited artifact's own paper**; source table quoted in `EXTERNAL-VERIFICATION.md` Task 2 (Fig. 3, §4.2) | AX, direct PDF read | https://arxiv.org/abs/2506.07982 |
| medagentbench25 | MedAgentBench: A Realistic Virtual EHR Environment to Benchmark Medical LLM Agents | Jiang, Black, Geng, Park, Zou, Ng, Chen | 2025-01-24 (v1); v2 2025-02-12 | arXiv cs.LG preprint; **peer-reviewed as** "MedAgentBench: A Virtual EHR Environment to Benchmark Medical LLM Agents," NEJM AI, Vol. 2, Issue 9, published 2025-08-14 | AX (direct PDF read, Table 3 quoted), WS (NEJM AI bibliographic details; full text paywalled, 403 on direct fetch) | https://arxiv.org/abs/2501.14654 ; DOI 10.1056/AIdbp2500144 |
| taubenchcom_leaderboard | taubench.com — live τ²-bench / τ³-bench leaderboard | Sierra | accessed 2026-08-22 | Not a citable paper — a live, continuously-updated public leaderboard linked directly from the audited repo's README at the pinned commit | direct fetch | https://taubench.com |

## Panel-response citations (added 2026-08-29, verified via WebSearch against arXiv/publisher pages, not yet run through the Scopus workflow)

Added to close REV-8 of the pre-submission panel response: qualify the "no published audit" universal and concede a Reset Leak precedent. All five confirmed against a publisher or hosting page (ACL Anthology, NeurIPS proceedings, ACM DOI, IEEE/ICST page) rather than arXiv listing alone, but the formal Scopus confirmation pass has not been run — do before the bibliography is frozen.

| Key | Title | Authors | Year | Venue | Source | URL/DOI |
|---|---|---|---|---|---|---|
| kapoor24matter | AI Agents That Matter | Kapoor, Vaithilingam, et al. | 2024 | TMLR; already cited as an optional background source in this file's gap-sweep table (row "— (background, not a hit)") | AX, WS | arXiv:2407.01502 |
| betterbench24 | BetterBench: Assessing AI Benchmarks, Uncovering Issues, and Establishing Best Practices | Reuel, Hardy, Smith, Lamparth, Hardy, Kochenderfer | 2024 | NeurIPS 2024 Datasets and Benchmarks Track (Spotlight) — confirmed via `proceedings.neurips.cc` paper page | AX, WS | arXiv:2411.12990 |
| utboost25 | UTBoost: Rigorous Evaluation of Coding Agents on SWE-Bench | Yu, Zhu, He, Kang | 2025 | ACL 2025 (2025.acl-long.189) — confirmed via ACL Anthology | AX, WS | arXiv:2506.09289 |
| gyori15 | Reliable Testing: Detecting State-Polluting Tests to Prevent Test Dependency (PolDet) | Gyori, Shi, Hariri, Marinov | 2015 | ISSTA 2015 — confirmed via ACM DOI page | WS | DOI 10.1145/2771783.2771793 |
| idflakies19 | iDFlakies: A Framework for Detecting and Partially Classifying Flaky Tests | Lam, Oei, Shi, Marinov, Xie | 2019 | ICST 2019 (not ISSTA, as sometimes miscited) — confirmed via IEEE/ICST publication listing | WS | N/A |

## AgentDojo and MM-ToolSandbox papers (added 2026-08-23, verified via Consensus 2026-08-21)

Two more audited-artifact papers, keyed to match `paper/main.md`'s [agentdojo24] and [mmtoolsandbox26] citations (currently marked `(*)` there, not yet logged here before this pass).

| Key | Title | Authors | Year | Venue | Source | URL/DOI |
|---|---|---|---|---|---|---|
| agentdojo24 | AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents | Debenedetti, Zhang, Balunović, Beurer-Kellner, Fischer, Tramèr | 2024 | **CONFIRMED via Scopus (2026-08-23):** "Advances in Neural Information Processing Systems", vol. 37, 2024, conference paper, exact title/author match, 63 citations. Scopus does not tag NeurIPS sub-tracks, so the specific "Datasets and Benchmarks Track" claim is not independently distinguished from the main proceedings — the parent venue (NeurIPS 2024) is confirmed, the track label is not | CO, SC | arXiv:2406.13352, DOI 10.48550/arxiv.2406.13352 |
| mmtoolsandbox26 | MM-ToolSandBox: A Unified Framework for Evaluating Visual Tool-Calling Agents | Ma, Feng, Metz, Lu, Verma, Dehghan | 2026 | arXiv, preprint — no Comments/Journal-ref acceptance claim on the abstract page; matches the audited `apple/ml-mmtoolsandbox` repo; not yet Scopus/publisher-confirmed | CO | arXiv:2607.11818, DOI 10.48550/arxiv.2607.11818 |

## Evaluator-layer and aggregate-score citations (added 2026-08-30)

Two related-work citations added to strengthen, respectively, §II's evaluator-layer-fragility discussion beside Tool-Veritas and §IV's aggregate-vs-per-dimension framing of score-at-risk. Both verified directly against their arXiv abstract pages (AX, fetched 2026-08-30: title, full author list, submission/version dates, primary category, Comments field, and DOI all read off the page directly) and cross-checked via the Consensus connector, which lists each as an arXiv-only record (no journal/venue field), corroborating preprint status independent of the abstract-page check.

| Key | Title | Authors | Year | Venue | Source | URL/DOI |
|---|---|---|---|---|---|---|
| judgesense26 | JudgeSense: A Benchmark for Prompt Sensitivity in LLM-as-a-Judge Systems | Bellibatlu, Raff, Zhang | 2026-04-26 (v2 2026-05-07) | arXiv cs.CL, preprint — no venue; Comments field lists code/dataset links only, no acceptance claim; Consensus lists it as an ArXiv-only record, 6 citations, no journal field | AX, CO | arXiv:2604.23478, DOI 10.48550/arXiv.2604.23478 |
| rised26 | RISED: A Pre-Deployment Evaluation Framework for High-Stakes AI Decision-Support Systems, with Application to Healthcare | Bellibatlu, Singh, Jajoo, Lakhanpal, Israni | 2026-05-13 (v2 2026-05-30) | arXiv, preprint — Comments field states "To be submitted to Expert Systems with Applications (Elsevier)," i.e. not yet submitted anywhere; Consensus lists it as an ArXiv-only record, 0 citations, no journal field | AX, CO | arXiv:2605.12895, DOI 10.48550/arXiv.2605.12895 |

## Consensus usage note

Consensus searches run earlier on 2026-08-21 (Day 1 gate) returned 20 results each; the entries above are the subset judged relevant. Consensus indexes Semantic Scholar, PubMed, Scopus and arXiv, so that sweep was not blind to Scopus-indexed work, but it was never a substitute for the venue-confirmation pass.

**Later the same day**, during the venue-confirmation and gap-sweep pass, the Consensus connector (`mcp__3e9661f8-0c32-46d8-9a53-dcee9d411a4b__search`) returned "The user's connection to this connector was invalidated" on every call, including on retry. This is a user-side reconnection issue, not a query problem. Both jobs fell back to the next step in the standing rule's search order (Scopus, then publisher pages / direct fetch) as instructed; the gap sweep additionally used WebSearch/WebFetch since Consensus's broad-recall academic search has no direct substitute among the other tools available.

**2026-08-21, reconnected.** The Consensus connector came back later the same day. The deferred gap-sweep queries were rerun through it — the same six angles, no year/domain/study-type filters, 20 results per query, all six batched in two groups of three. Results are folded into the Gap sweep table above (rows 7–11 and the second background row, marked **CO**); rows 1–6 and the first background row remain the earlier WebSearch-sourced findings (marked **WS**). No metadata (venue/year/DOI) conflicts arose between the Consensus rerun and any already-cited entry in this file — the rerun's hits on already-known papers (ToolGate, Agent Behavioral Contracts) matched the existing rows' titles and DOIs exactly; it surfaced only citation counts as new, non-conflicting information. The closest hit to the core claim across the full six-angle sweep, this pass or the last, is LiveClawBench (row 7): it names state-transition/side-effect loss in benchmark tool mocks as a real problem but addresses it by building better mocks prospectively, not by auditing already-published tool implementations retrospectively — which is the gap this project fills. Angle 6 (a named "phantom effect" / "no-op side effect" defect class) again returned nothing on point; the nearest is a security paper's "effect forgery" (row 11), a different field's word for a different concern. No hit from this rerun forces a narrowing of the core claim.

## Task-completion / side-effect-verification literature (added 2026-09-03, co-author review response)

Full analysis in `report/lit-tool-completion-verification.md`, produced in response to a co-author review comment: a
reviewer will ask whether other ways to verify that a tool task actually completed already exist (e.g., checking whether a
file genuinely changed on disk rather than trusting a returned success signal). Six Consensus queries (state-based agent
grading; tool-call side-effect verification vs. self-report; postcondition/runtime verification of API side effects;
differential testing and mock/stub fidelity; grader/harness-validity auditing; property-based testing of stateful
systems), plus one follow-up query on the classic web/desktop/mobile agent benchmarks by name. Verdict: this literature is
real and substantial, but every mechanism found grades an *agent* (or a benchmark's *grading script*) against the
benchmark's own tool/environment layer taken as ground truth; none re-executes that tool layer against its own declared
contract, which is this project's claim. Scopus was not attempted (browser-only per standing rule); ten queries are listed
in the report file for the main session to run before the bibliography is frozen.

| Key | Title | Authors | Year | Venue | Source | URL/DOI |
|---|---|---|---|---|---|---|
| webarena24 | WebArena: A Realistic Web Environment for Building Autonomous Agents | Zhou, Xu, Zhu, Zhou, Lo, Sridhar, Cheng, Ou, Bisk, Fried, Alon, Neubig | 2024 | **ICLR 2024** — confirmed via `proceedings.iclr.cc` conference-paper PDF (not yet Scopus-confirmed; see queries list) | AX, WS, PB | arXiv:2307.13854 |
| appworld24 | AppWorld: A Controllable World of Apps and People for Benchmarking Interactive Coding Agents | Trivedi, Khot, Hartmann, Manku, Dong, Li, Gupta, Sabharwal, Balasubramanian | 2024 | **ACL 2024** — confirmed, arXiv Comments field reads "ACL'24 Camera Ready" (not yet Scopus-confirmed) | AX, CO | arXiv:2407.18901 |
| osworld24 | OSWorld: Benchmarking Multimodal Agents for Open-Ended Tasks in Real Computer Environments | Xie, Zhang, Chen, Li, Zhao, Cao, Hua, Cheng, Shin, Lei, Liu, Xu, Zhou, Savarese, Xiong, Zhong, Yu | 2024 | **NeurIPS 2024 Datasets and Benchmarks Track** — confirmed via `proceedings.neurips.cc` conference-paper PDF (not yet Scopus-confirmed) | AX, WS, PB | arXiv:2404.07972 |
| androidworld25 | AndroidWorld: A Dynamic Benchmarking Environment for Autonomous Agents | Rawles, Clinckemaillie, Chang, Waltz, Lau, Fair, Li, Bishop, Li, Campbell-Ajala, Toyama, Berry, Tyamagundlu, Lillicrap, Riva | 2025 | **ICLR 2025** — confirmed via `proceedings.iclr.cc` abstract page (not yet Scopus-confirmed) | AX, WS, PB | arXiv:2405.14573 |
| agentdiff26 | Agent-Diff: Benchmarking LLM Agents on Enterprise API Tasks via Code Execution with State-Diff-Based Evaluation | Pysklo, Zhuravel, Watson | 2026 | arXiv, **preprint only** — Comments field reads "Under review for KDD 2026"; a Consensus record showing a KDD proceedings volume/DOI is therefore premature and not treated as confirmed | AX, CO | arXiv:2602.11224 |
| falsesuccess26 | From Confident Closing to Silent Failure: Characterizing False Success in LLM Agents | Advani | 2026 | arXiv, Comments field reads "Accepted to FAGEN@ICML2026" — an **ICML 2026 workshop**, not the main conference; not yet Scopus/publisher-confirmed | AX, CO | arXiv:2606.09863 |
| evidencebounds26 | Can Agent Benchmarks Support Their Scores? Evidence-Supported Bounds for Interactive-Agent Evaluation | Gao, Zhou | 2026 | arXiv, preprint — no Comments/Journal-ref acceptance claim on the abstract page | AX, CO | arXiv:2605.10448 |
| ajbench26 | AJ-Bench: Benchmarking Agent-as-a-Judge for Environment-Aware Evaluation | Shi, Wang, Zhao, Chen, Feng, Hao, Su, Gu, Su, Cai, He | 2026 | **ACL 2026 Findings** — confirmed, arXiv Comments field reads "Accepted to ACL 2026 Findings" (not yet Scopus-confirmed) | AX, CO | arXiv:2604.18240 |
| real25 | REAL: Benchmarking Autonomous Agents on Deterministic Simulations of Real Websites | Garg et al. | 2025 | arXiv, preprint — venue not yet confirmed | CO | arXiv:2504.11543 |
| tiwari24rick | Mimicking Production Behavior With Generated Mocks | Tiwari, ... | 2024 (journal); tool demo at ICST 2023 | IEEE TSE, DOI 10.1109/tse.2024.3458448 (journal version); ICST 2023 tool paper "RICK: Generating Mocks from Production Data," DOI 10.1109/icst57152.2023.00051 — both Consensus-listed with full venue metadata; not independently Scopus-confirmed this pass | CO | DOI 10.1109/tse.2024.3458448 |

`zhu25mockassertions` (Understanding and Characterizing Mock Assertions in Unit Tests, ACM PACMSE 2025, DOI 10.1145/3715741)
was already logged as a background row in the Gap-sweep table above; this pass promotes it out of "background, not a hit"
into the report's comparison table, since the co-author's question makes it directly relevant rather than incidental —
its empirical finding (return-value assertions cannot observe certain side effects, so mock assertions exist to fill the
gap) is cited as independent SE-literature support for the premise that a returned status is an incomplete completion
oracle, not as a competing method.

## Verification and gap-closing pass (added 2026-09-05)

Hardens the 2026-09-03 task-completion literature check above for citation. Full narrative, corrections, and the drop-in
related-work subsection are in `report/lit-tool-completion-verification.md`'s "Verification and gap-closing pass,
2026-09-05" section; this entry logs only the venue-confirmation status changes and the new citation keys.

**Corrections to existing entries:**

- `agentdiff26` — the characterization (state-diff contract, containerized enterprise-API replicas) is confirmed correct
  by direct abstract re-fetch. The venue caution must get **stronger**, not weaker: the paper's own GitHub repository
  (`github.com/agent-diff-bench/agent-diff`) now self-cites a full KDD '26 proceedings entry, but this is uncorroborated
  by any independent source. dblp lists the work as an "informal publication" (arXiv only), no ACM DL entry was found,
  and the arXiv abstract page itself (v3, 2026-04-28) still reads "Pre-Print. Under review for KDD 2026." KDD 2026
  (Jeju Island, August 9-13) has already concluded relative to today's date, and the paper's continued absence from
  dblp's proceedings listing is meaningful negative evidence, though not conclusive (ACM DL indexing can lag a
  conference by some weeks). Continue citing as preprint, under review; re-check dblp and ACM DL immediately before the
  bibliography freezes, not just Scopus. Do **not** adopt the GitHub repository's self-citation — a project that treats
  agents' own success self-reports as unverified evidence should not treat a benchmark author's own repository
  self-citation as verified venue confirmation either.
- `falsesuccess26` — venue now independently confirmed beyond the arXiv Comments self-report: FAGEN ("Failure Modes in
  Agentic AI") has its own workshop site (`fagen-workshop.github.io`) and OpenReview venue group
  (`openreview.net/group?id=ICML.cc/2026/Workshop/FAGEN`), both confirming a non-archival ICML 2026 workshop held
  2026-07-10 in Seoul. Also: the existing report's drafted related-work paragraph states the false-success rate as
  "45-76% of failures depending on the domain," which silently mixes a tau2-bench figure (45-48%, single-control
  domains) with an unrelated AppWorld figure (75.8%) as though they were one range; this should not be repeated in any
  paper text. The finished subsection prose below cites no percentage from this paper, by design.
- `evidencebounds26` — the worked example (outcome check verifies "Save" was clicked, not that the record changed) and
  the "audits the checker, not the tool" characterization are both confirmed verbatim against the abstract. No Comments
  or Journal-ref field exists on the abstract page; "no venue claim" stands exactly as previously logged.

**New keys** (all preprint, no venue claim on the arXiv abstract page as of this pass; Scopus/publisher confirmation not
yet run):

| Key | Title | Authors | Year | Venue | Source | URL/DOI |
|---|---|---|---|---|---|---|
| buildingtotest26 | Building to the Test: Coding Agents Deliver What You Check, Not What You Requested | Ma, Kereopa-Yorke, Schultz | 2026-06-26 | arXiv cs.SE, preprint — no Comments/Journal-ref acceptance claim | AX, CO | arXiv:2606.28430 |
| evalengineering26 | Towards Evaluation Engineering: An Empirical Study of ML Evaluation Harnesses in the Wild | Zhao, Wang, Bangash, Adams, Hassan | 2026-05-22 | arXiv cs.SE, preprint — no Comments/Journal-ref acceptance claim | AX, CO | arXiv:2605.24213 |
| mirage26 | MIRAGE: Online LLM Simulation for Microservice Dependency Testing | Zhang | 2026-04-06 (v4 2026-06-26) | arXiv cs.SE, preprint — no Comments/Journal-ref acceptance claim | AX, CO | arXiv:2604.04806 |
| agentpropbench26 | Auditing Automated Evaluation, Error Propagation, and Runtime Mitigation in Tool-Using Language Agents | Gurram | 2026-04-17 (v2 2026-08-10) | arXiv cs.AI, preprint — no Journal-ref; Comments field lists page/figure/table counts and a code link only, no acceptance claim | AX, CO | arXiv:2604.16706 |
| correctnessillusion26 | The Correctness Illusion in LLM-Generated GPU Kernels | Sarkar | 2026-06-18 (rev. 2026-07-21) | arXiv cs.SE, preprint — Comments field promises companion papers "next week," no acceptance claim | AX, CO | arXiv:2606.20128 |

Not logged with its own row (mentioned only in the report's prose): **ClawsBench** (arXiv:2604.05172) names "silent
contract modification" as one of eight recurring unsafe-agent-behavior patterns; this is an agent-side safety-boundary
violation, not a benchmark tool's own precondition/postcondition contract, and is a terminology near-miss only, in the
same family as Tool-Veritas's "implementation-specification mismatch" and ContractGuard's "effect forgery," both
already disposed of above. Its own Consensus venue tag carries the same KDD-proceedings-DOI-is-really-the-arXiv-DOI
artifact documented for `agentdiff26` above and should be treated with the same skepticism if cited.

Six Consensus search angles were run to close the first pass's stated gaps: postcondition/runtime verification of side
effects; simulator/sandbox fidelity for agent environments; harness/grader correctness bugs in ML and agent benchmark
evaluation; differential/metamorphic testing of tool or API implementations; mock/stub fidelity; and validity of
execution-based evaluation. The first and fourth of these returned only literature already known to this project. ACM
DL's search endpoint returned HTTP 403 to direct fetch and could not be queried for a general sweep; dblp and a direct
ACM DL fetch were used only for the targeted `agentdiff26` venue check in Part 1 of the report. Scopus remains unreached
this pass; all ten Scopus queries listed in the original 2026-09-03 entry above, plus a new one for `agentdiff26`
(`TITLE("Agent-Diff") AND TITLE("state-diff")`, to check specifically for a dblp/ACM DL proceedings entry, not just a
KDD volume/DOI) must still be run before the bibliography is frozen.

## Seven-entry venue/year re-verification (2026-09-11)

**Scopus unreachable.** Scopus (`scopus.com`) served only the logged-out public marketing page with a "Check access"
prompt on every attempt this pass — the institutional session referenced in earlier passes is gone. No credentials
were entered and no account was created (standing rule). All seven entries below were instead confirmed against
publisher/proceedings pages, the ACL Anthology, OpenReview, and dblp, per the rule's sanctioned alternative route.
`dl.acm.org` also blocked automated access on this pass (Cloudflare "Verify you are human" interactive challenge); per
the standing rule against bypassing or completing CAPTCHAs/bot-detection, this challenge was not attempted, and ACM DL
is recorded as unreachable rather than silently skipped.

| # | Key | Verdict | Settling URL | Bib changed? |
|---|---|---|---|---|
| 1 | `webarena24` | **Confirmed: ICLR 2024 Poster.** | `iclr.cc/virtual/2024/poster/17826` (official ICLR virtual program page; title and full author list — Zhou, Xu, Zhu, Zhou, Lo, Sridhar, Cheng, Ou, Bisk, Fried, Alon, Neubig — match exactly, tagged "2024 Poster") | No — already correct |
| 2 | `androidworld25` | **Confirmed: ICLR 2025.** | `proceedings.iclr.cc/paper_files/paper/2025/hash/01a83bc2f2732a58e6aa731e659e7101-Abstract-Conference.html` (official ICLR proceedings page; title and author list — Rawles, Clinckemaillie, Chang, et al. — match) | No — already correct |
| 3 | `osworld24` | **Confirmed: NeurIPS 2024, Datasets and Benchmarks Track.** | `proceedings.neurips.cc/paper_files/paper/2024/hash/5d413e48f84dc61244b6be550f1cd8f5-Abstract-Datasets_and_Benchmarks_Track.html` (official NeurIPS proceedings page; title matches exactly, track named verbatim) | No — already correct |
| 4 | `appworld24` | **Confirmed: ACL 2024, long paper (Best Resource Paper award).** | `aclanthology.org/2024.acl-long.850/` (ACL Anthology record; title matches, "Proceedings of the 62nd Annual Meeting of the ACL (Volume 1: Long Papers)," Bangkok, Aug 2024) — upgrades the prior evidence base off the arXiv Comments field alone, per the task's instruction | No — venue/year already correct; now backed by the Anthology rather than the arXiv self-report |
| 5 | `agentdiff26` | **Correction: still not KDD 2026 (dblp/ACM DL keep not corroborating that self-citation), but the paper is not a bare unaccepted preprint either — OpenReview shows it accepted as a non-archival poster at a different, real venue: the "Second Workshop on Evaluating Evaluations" (EvalEval) at ACL 2026.** | Three sources, triangulated: (a) `dblp.org/search?q=Pysklo` returns only a bare author-name stub with zero attached publications — no KDD record, consistent with the prior pass; (b) `dl.acm.org` was unreachable (Cloudflare human-verification wall, not bypassed) and a `site:dl.acm.org` web search for "Agent-Diff" returned no matching record either; (c) the OpenReview API record at `api2.openreview.net` (forum id `IIyIrKwKFV`) gives, for the exact title/author match (Hubert M. Pysklo, Artem Zhuravel, Patrick D. Watson; `authorids` `~Hubert_M._Pysklo1` etc.), `"venue":"Eval Eval @ ACL 2026 Poster"`, `"venueid":"aclweb.org/ACL/2026/Workshop/EvalEval"`, `"archival_status":"Non-archival"` — independently corroborated by the official ACL 2026 workshops list at `2026.aclweb.org/program/workshops/`, which lists "Second Workshop on Evaluating Evaluations (EvalEval)," Saturday July 4th. The arXiv abstract page's Comments field (v3, 2026-04-28) still reads "Pre-Print. Under review for KDD 2026" and was **not** adopted, per instruction — that KDD self-citation remains uncorroborated by dblp or ACM DL and KDD 2026 (Aug 9-13) has already concluded with no trace of this paper in either index | **Yes** — `references.bib` `agentdiff26` note field changed from "Preprint, under review for KDD 2026; not corroborated by dblp or ACM DL." to name the confirmed EvalEval/ACL 2026 non-archival poster venue and explicitly reject the KDD self-citation. Flag for the authors: `paper/latex/main.tex` lines 232-237 (a comment, not manuscript prose) still describes Agent-Diff as "cited only as an unaccepted preprint under review for KDD 2026" and line 249's related-work sentence groups it with Gao and Zhou as "two preprints" — both are now slightly stale given this finding, but `main.tex` was out of scope for this pass and was not edited |
| 6 | `evidencebounds26` | **Confirmed: still no venue.** | `arxiv.org/abs/2605.10448` — abstract page carries no Comments field, no Journal-ref field; only a DataCite-issued arXiv DOI. No accepted-venue claim exists anywhere to adopt | No — already correct |
| 7 | `falsesuccess26` | **Confirmed: accepted, non-archival poster, FAGEN workshop at ICML 2026.** | OpenReview API record (`api2.openreview.net`, paperhash `advani|from_confident_closing_to_silent_failure...`, `authorids` `~Laksh_Advani1`) gives `"venue":"FAGEN@ICML 2026 Poster"`, `"venueid":"ICML.cc/2026/Workshop/FAGEN"` — cross-checked against the workshop's own site `fagen-workshop.github.io` (confirms "ICML 2026 Workshop," non-archival, held 2026-07-10, Seoul) | No — already correct, now backed by the OpenReview venue record directly rather than only the workshop site |

**Not confirmable and correctly left as a preprint:** none of the seven required leaving as an unconfirmed preprint —
five were already correctly stated and are now backed by stronger, non-Scopus sources; one (`agentdiff26`) needed a
correction away from an unconfirmed preprint-under-review framing toward a different, independently confirmed
non-archival venue; one (`falsesuccess26`) gained a second, independent confirmation of what was already recorded.
`agentdiff26`'s self-cited KDD 2026 entry was explicitly not adopted, consistent with the standing instruction, since
neither dblp nor ACM DL corroborates it.

## Coverage sweep, 2026-09-13 (Consensus, Scopus-indexed)

Run against the paper's own claims rather than its existing citation list. Consensus covers
Semantic Scholar, PubMed, Scopus and arXiv. Queries: tool implementation defects in agent
benchmark environments; fault injection to validate an evaluation harness; agent defect
taxonomy with static detection.

**One venue determination overturned.** `agentdiff26` was recorded as a non-archival EvalEval at
ACL 2026 poster because its GitHub self-citation of a KDD entry was not corroborated by dblp or
the ACM DL when checked. It is now returned as Proceedings of the 32nd ACM SIGKDD Conference on
Knowledge Discovery and Data Mining, DOI 10.1145/3770855.3817555, by both Consensus and an
independent web search. The ACM DL page 403s an unauthenticated fetch, so the DOI rests on two
indexers. The bib entry is now `@inproceedings` with that DOI.

**One work added.** `agentdefects26`, Ning et al., IEEE Transactions on Software Engineering
2026, DOI 10.1109/tse.2026.3658554. Eight agent code defect types from 2,604 developer reports
plus a static detector over code property graphs. Confirmed peer-reviewed by a Consensus query
with preprints excluded. Closest uncited work to ours and now disposed in II-C: their defects sit
in the agent application, ours in the environment the agent is scored against.

**Searched and not cited, with the reason.** ToolBench-X (arXiv 2606.25819) injects specification
drift and output drift into tool environments, but measures agent recovery rather than whether a
tool honours its own contract. ToolMisuseBench (arXiv 2604.01508) and AgentCheck (arXiv
2607.11098) both replay injected tool faults, again scoring the agent. Harness-Bench (arXiv
2605.27922) and the unified evaluation framework (arXiv 2605.27898) show benchmark scores reflect
harness choices, which is adjacent to our thesis but at the scaffold layer rather than the tool
body. None changes a claim in the paper, and at ten pages each would displace a disposal that
does.


## Venue updates, 2026-11-09 (camera-ready)

- toolgate26: now published, Findings of the Association for Computational Linguistics: ACL 2026, pp. 9653-9684. Confirmed on the publisher page https://aclanthology.org/2026.findings-acl.470/ (BibTeX fetched from the Anthology). Supersedes the "confirmed preprint-only" row above.
- tau2bench25: now published, ICML 2026, PMLR vol. 306, pp. 6736-6782. Confirmed on https://proceedings.mlr.press/v306/barres26a.html (publication date 2026-09-29). Supersedes the "preprint" row above.
- Search hits only, NOT confirmed on a publisher page (the proceedings sites refused automated fetches): taubench24 (ICLR 2025), abcchecklist25 (NeurIPS 2025 D&B, published title "... in Building ..."), constructvalidity25 (NeurIPS 2025 D&B), agentdojo24 track label. Left as arXiv identifiers in the bib.
- chen18: Crossref (DOI 10.1145/3143561) gives published-online 2018-01-04 and the vol. 51 no. 1 issue 2019-01-31; the bib's 2019 matches the issue year.
