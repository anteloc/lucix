# [Feature] Roadmap: improve MCP usability and performance under bounded resources

## Issue by user1 (2026-10-08)

**Before submitting**

- [x] I searched open and closed issues and pull requests for related work.
- [x] I removed credentials, tokens, private host paths, and sensitive target data.

**Area**

MCP or agent integration; Evidence, artifacts, or reconstruction; native analysis or decompilation.

**Current limitation**

The intended workflow is: connect to REA once, select a target and question, and begin analysis. Validation of the actual published `rea-agents@6.0.0` package finds unnecessary startup/context costs and failures that interrupt this workflow: ordinary JavaScript analysis can disconnect a default MCP client, client cancellation does not promptly stop analysis, and first Windows Ghidra analysis can exceed the client's default deadline on a constrained host.

This is a tracking issue for one workflow outcome: responsive, reliable MCP analysis with measured CPU, memory, disk, and context costs. Existing issues remain the owners of their specific contract decisions and failures. The work items below can be implemented independently; this issue does not select a new universal result contract.

**Validated baseline**

Validation date: 2026-10-08. Published package: `rea-agents@6.0.0`, release revision `6fee42689ae6e95a0182e0d4d0f55644e73e72be`. MCP client/server SDK: 2.3.1. Linux tests used Node 24.18.0; native Windows tests used Node 22.19.0, Ghidra 12.1.4, and JDK 21. Heavy lanes ran sequentially with two CPUs and explicit heap budgets. Timing values describe these runs, rather than universal product limits.

| Observation | Measured behavior | Owning boundary / related work |
| --- | --- | --- |
| Large discovery payload | 139 tool definitions occupy 2,038,662 UTF-8 bytes. First `tools/list`: 589 ms; subsequent requests: 252–462 ms. | REA catalog and SDK schema projection; #723. |
| All output validators compiled before the first call | First `binary_session`: 3.36 s, including 139 client-side validator compilations taking 3.02 s before request transmission. Warm call: 25.7 ms. Refreshing the list causes another 139 compilations, taking 2.96 s. | Pinned client SDK cache/validator behavior; distinct from server execution. |
| Repeated response representations | A small application fixture with 3,020 inventoried text bytes and nine parsed JavaScript files produces 847,473 Evidence bytes and a 3,559,384-byte MCP result: 4.20 times the Evidence size. | REA result projection; #723. |
| Default MCP connection fails on a small source | A 28,279-byte, 300-function source analyzed without cancellation closes the connection with `ReadBuffer exceeded maximum size of 10485760 bytes`; the next ping fails. The same CLI analysis completes with valid 9,583,065-byte JSON and zero parse failures. | Result generation/projection, transport framing, and client consumption; #1053 and #1050. |
| Cancellation does not stop the observed workload | The client sends cancellation around 206 ms and rejects locally around 207 ms. The server subsequently logs successful analysis and attempts an oversized response. The 300-function ping takes 4.39 s; the 1,200-function ping fails. Sampled client/server family peaks: 1.17/1.84 GiB. | Application compute, MCP control responsiveness, publication, and lifecycle cleanup. |
| First Windows deep analysis exceeds the client deadline | With two CPUs and a 512 MiB Java heap, opening a source-owned native x86 PE succeeds in 4.90 s; first `binary_overview` fails at 60.073 s with `REQUEST_TIMEOUT`. Separate x86 and x64 CLI/MCP acceptance passes with 360-second call deadlines. | Client deadline versus provider startup/import/analysis; adjacent to #1048 and PR #974. |

Catalog decomposition: input-facing definitions occupy 584,364 bytes; output schemas occupy 1,452,214 bytes. The full and input-facing representations measure 492,944 and 141,245 `cl100k_base` proxy tokens respectively. These are tokenizer proxies for selected representations, not observed model context or billing. Host tool selection and treatment of output schemas must be measured separately.

The 6.0.0 real Notion CLI run completes and produces 336,236,132 bytes of valid output, with exact baseline Evidence identities and statistics. This confirms that complete analysis can succeed while result delivery remains expensive. The separate server-side `Invalid string length` failure in #1053 occurred even with an enlarged 1 GiB client buffer; it is distinct from the default 10 MiB framing failure reproduced above.

**Reduced reproduction**

Generate an inert, source-owned fixture in an isolated working directory:

```js
import { mkdirSync, writeFileSync } from "node:fs";

const source = Array.from({ length: 300 }, (_, i) =>
  `function selected_${i}(value) { const next = JSON.stringify(value); return next + 'item-${i}'; }`
).join("\n");
mkdirSync("fixture", { recursive: true });
writeFileSync("fixture/monolith.js", source);
```

1. Start the published `rea-agents@6.0.0` MCP server and connect with the pinned SDK 2.3.1 stdio client using its default receive-buffer setting.
2. List tools and call `binary_session` once, separating initial validator compilation from the subsequent analysis measurement.
3. Call the following tool with the fixture's absolute directory path, without cancellation, then ping the connection:

```json
{
  "name": "analyze_javascript_application",
  "arguments": {
    "input_path": "<absolute-fixture-directory>",
    "format": "directory"
  }
}
```

4. Compare with complete CLI analysis of the same bytes. The observed MCP failure is connection closure; the CLI result parses successfully.
5. In a separate session, repeat with an SDK abort signal scheduled 200 ms after the first analysis progress notification. Record the outgoing cancellation notification, server completion/publication, ping responsiveness, owned-resource cleanup, and the next tool call. Client-local rejection alone is not a passing cancellation test.
6. For the Windows deadline case, use a source-owned native x86 PE and configured bring-your-own Ghidra. Open with automatic provider selection, then call `binary_overview` with the SDK's unmodified default deadline. Compare a separate longer-deadline run under the same CPU/JVM budget. Keep client and provider deadlines separate in diagnostics.

The JavaScript fixture is parsed as text; its application code is not executed. Default framing failure and cancellation failure are separate experiments.

**Use cases**

- A new agent connects once and obtains a useful answer from a modest JavaScript application without special client tuning or a lost session.
- An analyst cancels expensive analysis and immediately continues investigating another question with the same MCP connection.
- An agent requests a relevant function, object, relationship, or facet from a large retained analysis without repeatedly moving the complete graph through model context.
- A Windows user starts first native analysis on a modest machine and receives useful progress, an accurate lifecycle outcome, and workable waiting/recovery guidance.

**Desired outcome and success criteria**

- Ordinary supported requests either deliver a usable result or a typed, actionable constraint/recovery outcome while preserving the connection. A complete analysis is distinguishable from successful result delivery.
- Complete Evidence remains available with exact identities, source locations, coverage, limitations, and unknowns. Caller-selected views relate honestly to the complete record and return useful findings inline.
- Cancellation is evaluated at server execution and publication boundaries. Once cancellation is observed, owned work stops promptly, cleanup completes, and a subsequent request succeeds. Completion/cancellation races have an explicit tested outcome.
- Catalog and validation optimizations preserve named contracts, the complete canonical inventory, schema validity after SDK conversion, correct cache invalidation, and representative client compatibility.
- Improvements are measured with the same fixture and budgets before and after the change, including latency and sampled resource peaks. Wire bytes and tokenizer proxies are distinguished from actual host/model context use.

**Acceptance ledger**

- [x] Default SDK framing: the 300-function fixture has a usable result/recovery workflow and a working subsequent ping/tool call.
- [x] Real large ASAR: complete analysis/Evidence identities match the CLI baseline; transport recovery and selected views work without re-running analysis solely to shrink the response.
- [ ] Cancellation: cover a single large file and many files, as well as parsing, graph completion, validation/hashing, and response preparation where applicable. Verify the actual stop/cleanup state and subsequent calls.
- [ ] Catalog: measure cold and repeated listing, bytes, validator compilation count/time, and representative tool selection tasks; validate the converted JSON Schema dialect and previously fixed client constraints.
- [ ] Cache correctness: cover tool metadata/availability changes, output-schema changes, and list refresh without stale validators or unnecessary recompilation.
- [ ] Compatibility: test structured consumers and text fallbacks before changing repeated response fields; preserve meaningful CLI/MCP parity and exact contract binding.
- [ ] Windows Ghidra: repeat native x86/x64 acceptance under bounded CPU/JVM settings; report client deadline, provider startup stages, progress, cancellation, target-byte identity, and owned-process/temp cleanup separately.
- [ ] Performance: record first/warm call latency, server event-loop responsiveness, serialization/transfer/client parsing costs, response and Evidence sizes, cancellation-to-stop latency, process-family RSS, CPU use, and retained/temporary disk growth. Repeat runs where host noise affects the conclusion.

**Authority boundaries and non-goals**

REA remains local-only; provider protocols stay in provider adapters and shared workflows stay behind CLI/MCP adapters. Ghidra remains bring-your-own, with the existing read-only Windows authority. Target bytes and user-owned databases remain protected by their existing lifecycle contracts.

Retain existing complete-result contracts during low-risk performance work. Any response-field removal or default-result change requires the specific compatibility decision tracked in #723/#1050; this roadmap does not authorize silent truncation. Preserve complete self-describing discovery and exact named schema binding, including the client compatibility work from #919.

Keep CPU, memory, temporary disk, and concurrency budgets explicit in validation. A worker implementation must account for large object-transfer/serialization allocations and owned-worker cleanup. Avoid multiplying workers merely to improve one elapsed-time number.

Transport authentication credentials and explicitly sensitive caller values remain protected. Public verification evidence uses source-owned fixtures and sanitized measurements rather than private host paths or target source.

**Alternatives considered**

- **Cache catalog projection:** reduces repeated computation but does not by itself reduce catalog wire size or model context.
- **Increase client buffers/heaps:** can enable some complete transfers but does not remove server single-string limits or improve result consumption; #1053 already distinguishes those failures.
- **Use CLI `--filter-output`:** useful for output selection, but it happens after full analysis and does not provide the same MCP workflow by itself.
- **Add more abort checks:** useful inside interruptible work, but cannot promptly process a cancellation notification while a long synchronous operation blocks the MCP event loop.
- **Increase a server/provider timeout:** does not extend another client's timer. Progress-based timeout resets require client support/configuration. PR #974 concerns the provider startup deadline, while this validation reproduced a separate 60-second client deadline.

**Possible direction**

T1 was completed in #1088. Implementation priority: effective cancellation next; low-risk catalog caching and Windows waiting guidance can proceed independently. Response representation changes and upstream-client optimization follow their own compatibility decisions.

- [x] **T1 — Reliable result delivery** (high priority; #1053/#1050): establish an honest transport-constraint outcome and a usable retained-Evidence/selected-view continuation. Preserve the full-result path and exact provenance. Measure analysis, admission, serialization, transfer, and client parsing independently.
- [ ] **T2 — Responsive cancellation** (high priority): investigate bounded worker isolation and cooperative yielding for heavy phases. Keep the MCP control path responsive, avoid duplicate large graph copies where possible, and test cancellation/publication races and cleanup before extending the approach to other domains.
- [ ] **T3 — Catalog projection/cache efficiency** (#723): cache the actual advertised schema representation at an appropriate SDK/adapter seam with correct invalidation. Evaluate schema-local reuse and input presentation through real client tasks before any representation change; keep the canonical inventory complete.
- [ ] **T4 — Response repetition** (#723): quantify the two repetition layers (`result` versus `evidence.normalized_result`, then text versus structured output). Evaluate compatible representations with actual consumers. Removing one layer alone does not guarantee that a real ASAR response fits ordinary clients.
- [ ] **T5 — Client output-validator compilation**: pursue per-tool lazy compilation and correct invalidation in the upstream SDK. For REA-controlled clients, evaluate the SDK's supported per-call `toolDefinition` option. Measure first call and refresh behavior while keeping validation active. Record external-client coverage separately from server improvements.
- [ ] **T6 — Windows first-analysis lifecycle** (related: #1048, PR #974): first profile launch, import, auto-analysis, and bridge readiness. Improve supported client waiting/progress guidance, then evaluate lifecycle improvements using existing session/task mechanisms where appropriate. Verify reuse boundaries and exact target binding before introducing any persistence.

**References**

- #723 — discovery/result repetition and public compatibility decision.
- #1050 — caller-selected large-result views.
- #1053 — server serialization failure after complete ASAR analysis.
- #1048 and PR #974 — adjacent Ghidra import/startup work; distinct from the client's request deadline.
- #919 — previously fixed catalog/client compatibility constraints to preserve.
- #746 and PR #1055 — completed large-ASAR algorithm/allocation work; the remaining transport/cancellation issues are separately verified here.
- [Published 6.0.0 source revision](https://github.com/morluto/rea/commit/6fee42689ae6e95a0182e0d4d0f55644e73e72be).
- [Result projection](https://github.com/morluto/rea/blob/6fee42689ae6e95a0182e0d4d0f55644e73e72be/src/server/toolResult.ts).
- [JavaScript analysis](https://github.com/morluto/rea/blob/6fee42689ae6e95a0182e0d4d0f55644e73e72be/src/application/javascript/JavaScriptArtifactAnalysis.ts) and [reconstruction lifecycle](https://github.com/morluto/rea/blob/6fee42689ae6e95a0182e0d4d0f55644e73e72be/src/application/javascript/JavaScriptArtifactReconstruction.ts).
- [Ghidra client startup lifecycle](https://github.com/morluto/rea/blob/6fee42689ae6e95a0182e0d4d0f55644e73e72be/src/ghidra/GhidraClient.ts).

## Comment 1 by user1 (2026-10-08)

Assigned this roadmap to myself to coordinate the work. T1 is implemented in #1088 and awaiting its final integrated CI run. Existing generated-input CI failures were independently fixed and merged through #1091; #1088 now includes that fix.

Real acceptance uses the complete Notion 7.6.1 and official Obsidian 1.12.7 ASARs, isolated installed packages, the SDK default receive buffer, Linux Node 24.18.0 and native Windows Node 22.19.0. Both retain the complete analysis, return an actionable 2,517-byte transport constraint, answer useful module traces, export all Evidence, preserve connection pings, and clean the session. Native Windows workflow peaks were 1.52 / 1.67 GiB under two CPUs and below-normal priority. Complete normalized results match across platforms apart from caller-selected input paths; Notion's full CLI bytes match the published 6.0.0 baseline exactly. Actual Chrome verification also covers a 9,331,405-byte PNG: full exported recovery under default budgets and byte-identical inline delivery with matched explicit larger budgets.

This completes the delivery/recovery portion, not the entire roadmap. Existing complete success contracts are preserved. Extended caller deadlines were used for the large-app acceptance, so the default waiting issue remains open.

T2 baseline on the full real Notion bundle confirms the late-cancellation bug: cancellation at Evidence creation rejects the client locally in 1.3 ms, but the server still completes and retains analysis, and a subsequent ping waits approximately 14 seconds. Work will address execution and publication boundaries rather than treating client-local rejection as successful server cancellation. Catalog/client compilation and representation work remain separate items.

## Comment 2 by user1 (2026-10-08)

The first T2 cancellation batch is merged in #1098 (`cc0ee2ed`), after all 23 checks passed. T2 remains open.

The application now cooperatively seals owned results, validates immutable JSON and hashes canonical Evidence, with cancellation checks before publication. CLI SIGINT/SIGTERM also reach the shared JavaScript application service. Complete result contracts, Evidence identities and CLI/MCP behavior are preserved.

Real full Notion and Obsidian tests independently observed server cancellation, no cancelled Evidence admission, a responsive connection and a usable subsequent request. Observed server-stop latency was approximately 7–12 ms for the tested sealing/hash phases. Native Windows full Obsidian export remained byte-identical to the previous verified export; the complete 429 MB export was independently checked and then deleted. A same-run Notion canonical-hash comparison preserved the exact digest with 10.4% hashing overhead; this batch improves cancellation correctness rather than claiming a throughput improvement.

Verification included 126 deterministic tests, static/generated-document checks, an isolated native Windows package installation and real full-artifact CLI/MCP workflows. No Muse Spark/opencode end-to-end claim is made.

Remaining T2 work includes single-file parsing, graph completion, full result validation and cancellation of full bundle export. The next investigation targets repeated graph validation and cloning; a shallow freeze or imported graph must never bypass external validation. Catalog and client-side validator work remain separate follow-up batches.

## Comment 3 by user1 (2026-10-08)

Merged #1112 as `ec6db0f0630c4b0b35f0db84c0030784c1aa58a6` after all 24 checks passed, including native Windows, Linux x64/arm64, and macOS Intel/Apple Silicon package lanes.

This completes another part of T2: exact privately authenticated immutable graphs are reused at final result validation; sealing and cross-graph binding traversal remain cancellable. Mutable/imported graphs still receive complete validation. The public contracts and full Evidence remain intact.

- Eight paired complete real Linux Notion/Obsidian analyses preserved exact IDs and independent normalized/full-Evidence digests. Final validation measured 10.6–14.9 seconds before and 16–28 ms after. Full analysis and RSS observations are in the PR; Obsidian memory was essentially unchanged.
- Native Windows same-main Obsidian analysis/trace/export passed. The entire 429,265,076-byte bundle is byte-identical before/after. Actual full Notion cancellation during semantic-graph sealing stopped server work in 9.875 ms and preserved prior Evidence and subsequent requests.
- After synchronizing main, both complete real applications passed again with the same commitments. 18 focused files passed (161 tests; four Linux-skipped Darwin-only tests), and native Apple CI passed.
- The Apple workflow's stale reference to a moved process test was corrected; this was a deterministic missing-file failure, not a flake.

**T2 remains open:** source parsing and graph constructor validation still contain synchronous intervals; complete bundle export cancellation remains follow-up work. The catalog, client validator and default Windows first-analysis waiting tasks are also still open.

A stale unused compiled generated catalog is tracked separately in #1113. The actual live `tools/list` was verified current; the initial consumer assumption in that report was corrected. Output-only schema reference experiments are being investigated for T3, with complete inputs/inventory retained and actual-client/semantic acceptance still required.

Large exports, obsolete isolated installs and intermediate measurements were cleaned after compact verification proofs were retained. No target application was executed and no private host paths were published.

## Comment 4 by user1 (2026-10-08)

#1116 is merged as `d1c904bac7977d44b06bf2f823587baedcc88b9e` and all 22 exact-head checks have passed. This closes the corrected #1113 unused-generated-artifact report. The real production catalog was already current; this is a package/storage improvement, not a stale-client-schema fix.

Same-source package comparison, including identical native Windows controls, removed only the unused test module. Every remaining file is byte-identical. Compressed REA package size fell 19.37%, and unpacked REA contents fell 51.44%; these percentages exclude dependencies. Old-source single-build/cache restoration, 22 focused tests, static/docs checks, full Linux package verification and native Windows parity for all 138 actual input/output schemas passed.

Owned baseline worktrees, the stopped verifier workspace and the previous native Windows package were removed after compact proofs. The broader #1065 tasks remain open. Output-only reference experiments are next: all inputs remain byte-identical and real captured session results validate through the pinned SDK; controlled first-call samples measured 3.302/2.834 seconds before and 2.473/2.608 seconds with references. These are client validator benchmarks, not real-application or model-context acceptance. Input-facing token cost is unchanged, so that gap is still explicit.

## Comment 5 by user1 (2026-10-09)

Merged #1143 after all 22 exact-head CI checks passed. This completes another part of T3 while retaining all 138 named contracts and complete input/output semantics.

Two sequential paired measurements on the same source baseline reduced the complete catalog from 1,996,829 to 1,746,799 bytes (-12.5%). Controlled first successful client calls improved from 3.635/3.251 s to 2.160/2.128 s; maximum process RSS fell from 557/581 MB to 468/467 MB. The input-facing projection remains 549,243 bytes and 133,214 fixed-tokenizer proxy tokens; this change does not reduce that context.

The final isolated native Windows package completed full Notion and Obsidian analysis with identical Evidence identifiers and complete selected traces. Direct feature queries, client schema validation, ping and cleanup passed under two-CPU/resource guards. Local checks passed 30 focused tests, six static tasks, docs checks and the complete installed-package CLI/MCP verifier. Complete inline results still use the existing typed transport-budget recovery.

The umbrella remains open and assigned. T2 still needs synchronous source parsing/constructor and export cancellation work; T3 still includes input-facing context/selection; T5 and the external-client waiting portion of T6 remain open. T4 is deferred pending its separate compatibility decision.

## Comment 6 by user1 (2026-10-09)

Merged #1149 after all 22 exact-head CI checks passed. This completes the full-bundle export cancellation portion of T2.

Native Windows full Notion and Obsidian runs observed actual staged bytes before cancelling. Before the change, cancellation rejected locally but serialization continued for 33.854 / 40.374 seconds and published 336,236,424 / 429,232,879 bytes. After the change, staged content disappeared in 28.694 / 39.140 ms and complete staging directories disappeared in 28.947 / 69.317 ms (20 ms polling granularity). The cancelled request did not publish a file; an existing destination retained its original bytes.

The next full export succeeded in the same session, with every byte matching the corresponding baseline SHA-256. Evidence IDs and complete selected trace digests also matched; ping, query, close and owned-output cleanup passed. The comparator uses the same pre-trace ledger checkpoint because queries can retain additional Evidence. Native process-family peaks were 1,399,402,496 / 1,633,468,416 bytes under two-CPU/heap guards, with no resource stop. Large exports and obsolete test installations were cleaned after compact proofs were retained.

Local verification passed 16 focused tests, all six static tasks, docs checks, and the complete installed-package CLI/MCP verifier. No real Hopper/Ghidra/browser claim is made for this export-only change.

The umbrella remains open and assigned. Synchronous source parsing and graph constructors still need cancellation work. A naive independent per-file semantic worker would change the current global node-budget allocation/order and cross-file bindings; realm-local immutable proofs also do not survive object transfer automatically. Worker payload, ownership, cleanup and full real-app memory/parity measurements are required before choosing that migration.

An input-schema reuse probe reduced projection-only bytes from 478,286 to 430,339, but left non-object roots for `project_managed_application_graph`, `inspect_web_page` and `inspect_electron_page`. Default advertised inputs remain unchanged until root normalization, referenced guidance and actual client/call compatibility are established. T3 is therefore partial; T5 and external-client waiting in T6 remain open. T4 remains deferred to its separate compatibility decision.

## Comment 7 by user1 (2026-10-09)

T3 input-schema follow-up is in draft PR #1162 and assigned work remains with N0zoM1z0. Executed SDK comparison preserves all 138 tools, all expanded input meaning/guidance, all output schemas and remaining metadata. Input-facing discovery bytes improve 6.54%; cl100k_base proxy tokens improve 3.43%, without a claim about every model host. Forty focused tests, static gates and generated-document checks pass. Native Windows complete Notion now has byte-identical full Evidence export and identical retained tracing; complete Obsidian and final packaged acceptance are in progress. Root-union inputs retain their established inline object presentation. No default result-view or transport-contract change is included. T2 parser/constructor cancellation, T5 client eager output compilation and T6 external waiting remain separate; this does not complete #1065 or #723.

## Comment 8 by user1 (2026-10-09)

The Ghidra caching part is addressed by #1211: explicit, profile-bound reads now reuse snapshots despite private project writes. Real Windows MCP verification covered repeat queries, atomic save/close, and replay in a fresh MCP process; target bytes and cleanup checks passed. This does not remove cold engine startup cost.

A fresh profile of the complete Notion 7.6.1 ASAR still shows a **12.5 s event-loop stall** during semantic graph construction. Whole-graph commitments and relationship validation dominate that stage. The analysis returned observations with 100,000 retained semantic nodes, 76,229 relations, and explicit coverage limits. Two CPUs, 1.5 GiB Node heap, sampled process-family peak 1.25 GiB.

Next: make the owned graph's commitment and relationship checks cooperative, retaining input schema cloning, canonical IDs, and all integrity checks. Large single-file parsing remains a separate step. Catalog/client context behavior and the compatibility-preserving default result remain open parts of this issue.

## Comment 9 by user1 (2026-10-09)

#1218 is merged with all 22 CI jobs green. Semantic graph commitment and integrity checks now yield through the cancellation driver while preserving input capture, all validation rules and canonical IDs.

The complete real Notion ASAR returns the same Evidence ID and retained observations. Its uninterrupted semantic factory interval drops from 12.50 s to 4.93 s. Actual stdio MCP cancellation during commitment stops the server in 4.7 ms, preserves prior Evidence and leaves the connection usable.

This remains a staged fix: one profiled pair took 62.89 s before and 66.14 s after, and whole-analysis maximum event-loop delay is still about 12 s. Source parsing, eager cloning/sorting, SDK-wide first-call schema compilation and the default full-result/context costs remain open.

## Comment 10 by user1 (2026-10-09)

Rechecked the DX-Ball working log against npm latest 6.1.0 and main `f4c99ab8a53806dd57dc24b3d5a600905bcb4686` on 2026-10-09. Real stdio MCP, finite process/CLI fixtures, real Linux Ghidra 12.1.4 and cross-session snapshot replay were exercised serially under bounded CPU/heap/family RSS. This audit does not rerun the full game or establish other host/provider coverage.

Confirmed correctness defects:

- #1241 (P1): default port normalization rewrites ordinary JSON numbers and does not retain the original terminal payload.
- #1242 (P2): a decoded RET is reduced to generic terminal flow with a misleading blanket limitation.

Remaining usability/performance work relevant to this roadmap:

- #1243: distinguish requested interior addresses from resolved batch procedure identity.
- #1245 and #1247: compact typed references, native selected facets and discovery of reusable retained dossiers. The existing selected-view workflow currently covers JS/ELF parents.
- #1248 and #1249: truthful snapshot counts and measured reduction of eager load/clone/serialization cost; lossless shared/compressed storage is a possible measured direction.
- #1250 and #1251: per-dimension capture truncation and actionable complete-file digest status/budgets.
- #1252 and #1253: bounded live capture progress and optional child finalization on timeout.
- #1255: prominently document supported Ghidra heap/CPU controls and actual limits.

Additional native/artifact capability requests are tracked separately: #1244 (instruction/prototype conflict diagnostics), #1246 (data-region access/alias view), #1254 (PE resource inventory). They do not redefine completion of this roadmap.

Cleared historical reports: uppercase/padded addresses now succeed; malformed addresses identify the field and accepted format. Oversized native MCP results return a typed transport resource constraint with retained Evidence/export recovery; a following ping succeeds. Main snapshot-backed primitive and dossier reads preserve facts without launching Ghidra (approximately 53/119 ms in this run); explicit cache provenance intentionally changes Evidence identity. Zero primitive cache entries did not mean missing Evidence. Child nonzero exit remains correctly separate from recorder success. Allocation-wrapper signature spelling also differs from the old log, so the old literal void report was not filed as a current defect.

Cold new-query cost remains owned by #1048: approximately 29.3 s on this main run versus millisecond warm reads. The historical large-snapshot ~1 GiB Node sample was not re-established on current main; #1249 explicitly separates current source evidence and small-run measurements from that old observation. Heap control already works; custom injected JVM flags are intentionally cleared.

The log's timeout-argument mistake, mutable aliases, numeric-only address parser, EOF launch, Wine/observer/compiler failures and repetitive catalog copies were project/client behavior. Existing function annotation already works in the ephemeral database; persistent source-ledger integration and external SDK/runtime lineage remain future workflow suggestions, not newly proven analysis defects. Newly reported #1231/#1232/#1233 were checked for overlap and left with their existing owners.

All new issues include verification scope, source pointers, recovery or acceptance criteria, priority/area labels and triage. No repository code changed; #740 remains deferred.

## Comment 11 by user1 (2026-10-09)

The requested follow-up batch now focuses on existing correctness, performance and usability, without adding analysis capabilities. Current main is `aa5750c2`.

Planned fixes: #1241 (normalization/source fidelity), #1242 (decoded return facts), #1243 (existing batch result identity), #1248 (snapshot receipt counts), #1249 (measured snapshot materialization cost), #1250 (existing capture completeness explanations), the diagnostic/documentation part of #1251, and #1255 (supported resource guidance).

New native/artifact views, field/ABI analysis, runtime streams and configurable finalization remain tracked for later. Existing result fields, canonical discovery and complete Evidence stay available. Each coherent change gets focused tests, actual affected CLI/MCP/provider verification, resource receipts and CI before merge. #740 remains deferred.

The #1241 branch already preserves ordinary JSON numbers and source PTY text when normalization changes a chunk; comparison uses the normalized projection and the comparison contract records the normalization version. Verification is in progress, so this is not a completion claim.

## Comment 12 by user1 (2026-10-09)

Rechecked current main `6ce3288f` with the identity-validation change in #1366. PR #1366 is merged as `53ed942a` after all 20 final-head validation jobs passed, including the actual real JavaScript recovery lane. Issue #1364 is closed, and the local main checkout is synchronized. This updates the older 6.0.0 measurements without attributing timing changes to this patch.

A real Notion ASAR was analyzed as inert text using the compiled CLI/MCP runtime, Node 24.18.0, two CPUs, a 1536 MiB Node heap and a 2304 MiB process-family guard. The same default SDK connection completed: analysis → actionable transport constraint/retained Evidence → summary/module views → structured invalid-input rejection → valid feature trace → close → expired-reference rejection → subsequent ping. Artifact SHA-256 stayed unchanged. Parent Evidence coverage and unknowns remain explicit, including the existing semantic node ceiling. This is a recovery workflow pass, not a claim that the complete result fits the default transport.

| Observed surface | Current measurement |
| --- | --- |
| Complete discovery | 139 tools; 1,866,644 serialized UTF-8 bytes; cold/warm lists 260/98/55 ms |
| Default first/warm `binary_session` | 2,678/25.5 ms; 139/0 validator preparations; response 406,854 bytes |
| Calls after list refresh | 2,315/2,178 ms; 139 validator preparations each, taking 2,279/2,110 ms |
| Application analysis call | 63.646 s; typed transport constraint 1,495 bytes with usable retained reference |
| Selected summary/module page | 75.6/15.4 ms; 23,486/20,742 response bytes |
| Feature trace after rejected comparison | 79.3 ms; 180,502 response bytes; successful output validation |
| Longest concurrent ping | 12.037 s |
| Entire workflow / sampled family peak | 73.746 s / 1.91 GiB |

Validator counts instrument SDK `getValidator` calls, not AJV code-generation internals; a cached selected schema can still receive a cheap `getValidator` call. The supported per-call `toolDefinition` path kept output validation active and prepared only the selected output schema. This does not fix external clients that use the SDK's default catalog-wide path. Serialized bytes are not measured model-host context or billing. This run did not exercise cancellation or the Windows default deadline.

Current remaining priorities:

- **T2:** large-file synchronous work still delays the control path. Measure actual cancellation delivery, stop/publication races and owned cleanup before choosing worker/cooperative-yield changes.
- **T3/T5:** preserve the complete named catalog and correct invalidation while addressing refresh-wide client validator compilation. Actual host tool selection/context remains unverified.
- **T4 / #723:** response repetition and structured/text compatibility remain a separate decision; no complete Evidence or default output fields were removed.
- **T6:** bounded Windows first-analysis waiting/progress and the client's default deadline still need their dedicated acceptance lane.
- **#1247 / PR #1345:** native dossier selected views are an available follow-up for review. Its contributor has not claimed real Ghidra/Hopper verification; full dossier discovery/reuse is still outside that PR's partial scope.

Previously reported #1241, #1242, #1243, #1248, #1249, #1250, #1255 and Windows/JADX #1262 are closed. #1251 remains open because only its digest diagnostics/documentation portion is complete; independent hashing budgets are still follow-up. Native reference views, capture progress/finalization and additional artifact capabilities remain with their existing issues.

This batch also merged schema portability #1302, regular-file admission #1273, Hopper restart #1275, extraction completeness #1319, attached-browser environment preservation #1321, wrong-host Ghidra admission #1280, streamed CLI JSON #1360 and package-pinned skill commands #1346 after final-head checks. #1366 fixes the additional CLI/MCP identity-validation mismatch found during this audit. #1065 remains open; #740 remains deferred.

## Comment 13 by user1 (2026-10-10)

Follow-up review of #1402, now merged as `499e2f54`: omitted provider raw results no longer synthesize a second copy of the normalized result. Explicit raw reports, complete normalized results, and text/structured delivery remain preserved; affected Evidence IDs change.

Verified 57 focused CLI, MCP, cleanup, and snapshot tests plus lint/module boundaries on the exact PR head. Full local typechecking was stopped by the 2 GiB process-family RSS guard, including serial attempts; CI static checks, all test shards, and real Apple CLI/MCP verification passed. The Intel macOS package job was still running at this update, so the complete CI run is not yet reported green.

A separate source-owned 80-function fixture through the compiled public stdio MCP surface measured 10,248,992 bytes for complete analysis versus 20,372 bytes for a retained summary, with matching text/structured content, parent linkage, and a successful subsequent ping. The complete 139-tool catalog measured 1,870,560 serialized bytes. These are response-byte measurements, not actual model token-use measurements. Catalog cost and text/structured repetition remain open under #723; this is partial progress, not closure of #1065.

## Comment 14 by user2 (2026-10-10)

**TL;DR:** I ran the T2 cancel test on Linux. The cancel reaches the server fast. The server only reads it when a long block of work ends. Then it stops and sends no reply. One late cancel did race a finished reply out.

I ran repro step 5 on main `8550913c` and the 6.3.0 release. Fixture: the issue's generator at 300 and 1,200 functions. Each run is one `analyze_javascript_application` call per session, done three times.

Cancel timing on main, median of 3 runs:

| Case | Cancel sent | Server stop | Reply sent | Next call |
| --- | --- | --- | --- | --- |
| 300, 200 ms after progress | 206 ms | 795 ms | No (3/3) | OK, 19 ms |
| 1,200, 200 ms after progress | 210 ms | 2,842 ms | No (3/3) | OK, 25 ms |
| 1,200, at 4,010 ms | 4,011 ms | 4,016 ms | No (3/3) | OK, 19 ms |

- The cancel waits for the first stage to end. At 1,200 functions, that block lasts 2.5 to 3 s. Pings wait too, up to 2.8 s. None failed.
- When the block ends, the server stops in a few ms. A cancel sent after the block stops it within 31 ms. The analysis does not finish.
- No child processes or temp files were left. No Evidence was kept for a cancelled call.
- One race run did send a reply. The server had finished 46 ms before the cancel. The reply went out 11 ms after it. The client dropped it, and the next call worked.
- The 6.3.0 release acts the same. The block is graph building, not parsing.

**Not run**

Edit: I ran the current release, 6.5.0, instead of 6.0.0. The results are in [this comment](https://github.com/morluto/rea/issues/1065#issuecomment-6182760992). Step 4 is still not run.

- Step 4, the CLI compare.
- ~~The 6.0.0 package.~~ I ran 6.5.0 instead.
- A real app, or many files at once.
- Windows or macOS.
- A heap snapshot. At 1,200 functions, server memory stays near 500 MiB after a cancel, up from 385 MiB. I don't know if that is held data.
- ~~An idle machine. Other test suites shared mine (load 6 to 13 on 24 threads). Treat the times as a bit noisy.~~ Rerun on main 69fe5b601, see below.

Edit: The idle-machine rerun on main 69fe5b601 is in [my new comment](https://github.com/morluto/rea/issues/1065#issuecomment-6102662188). The long block is gone there.

Thanks, N0zoM1z0, for the clear repro steps. I can share the harness if it helps.

<details>
<summary>Full tables (median [min–max] of 3 runs)</summary>

Times are ms from the tool call. "Server stop" is the server's own tool-done log line.

No cancel, main:

| Size | Analysis | Reply | Worst ping | Peak RSS | Next call |
| --- | --- | --- | --- | --- | --- |
| 300 | 1,422 [1,214–1,518] | typed `resource_constraint`, 1,529 B | 478 [423–553] | 744 MiB | 25 ms |
| 1,200 | 4,458 [4,444–4,836] | typed `resource_constraint`, 1,529 B | 2,317 [2,211–2,680] | 846 MiB | 23 ms |

Cancel, main:

| Case | Cancel sent | Server stop | Stop minus cancel | Reply sent | Worst ping after cancel |
| --- | --- | --- | --- | --- | --- |
| 300, 200 ms after progress | 206 | 795 [726–870] | 589 [520–664] | 0/3 | 544 [475–617] |
| 300, at 710 | 710 | 713 [712–741] | 3 [2–31] | 0/3 | 1 [1–2] |
| 300, at 1,280 | 1,281 | 1,291 [1,285–1,293] | 10 [5–12] | 0/3 | 1 [1–2] |
| 300, at 1,390 | 1,391 | 1,345 [1,232–1,395] | see below | 1/3 | 2 [2–2] |
| 1,200, 200 ms after progress | 210 | 2,842 [2,561–3,017] | 2,632 [2,352–2,812] | 0/3 | 2,589 [2,309–2,762] |
| 1,200, at 2,230 | 2,231 | 2,560 [2,540–2,733] | 328 [309–503] | 0/3 | 306 [287–479] |
| 1,200, at 4,010 | 4,011 | 4,016 [4,014–4,022] | 5 [3–10] | 0/3 | 3 [2–8] |
| 1,200, at 4,370 | 4,371 | 4,381 [4,374–4,381] | 10 [4–10] | 0/3 | 2 [1–3] |

The 1,390 runs split three ways. One stopped with no reply. One finished before its cancel timer fired. One finished first and its reply crossed the cancel.

Cancel, 6.3.0 release:

| Case | Cancel sent | Server stop | Reply sent | Next call |
| --- | --- | --- | --- | --- |
| 300, 200 ms after progress | 207 | 663 [653–736] | 0/3 | OK, 19 ms |
| 1,200, 200 ms after progress | 205 | 2,400 [2,371–2,448] | 0/3 | OK, 32 ms |

Every run: no ping failed, no child process, no temp file left. The server quit 43 to 90 ms after close. Family peak never passed 981 MiB.

</details>

<details>
<summary>Timeline, 1,200 functions, cancel 200 ms after progress</summary>

This run used a small preload to log when the server SDK aborts the request. It does not change REA code. It also slows the run a bit.

| ms | Where | Event |
| ---: | --- | --- |
| 0 | client | tool call starts |
| 5 | server | event loop blocks (3,132 ms) |
| 7 | server | progress: start of analysis |
| 207 | client | sends `notifications/cancelled`, rejects locally |
| 3,137 | server | event loop free |
| 3,142 | server | SDK aborts the request |
| 3,144 | server | 12 queued pings answered (worst 2,894 ms) |
| 3,147 | server | tool done, status error, no reply sent |
| 5,769 | client | next `binary_session` OK (41 ms) |

</details>

<details>
<summary>Where the event loop blocks (CPU profile, 1,200 functions)</summary>

| Stage | Wall ms | Blocks? | Main cost |
| --- | --- | --- | --- |
| Inventory and parsing | 2,809 | Yes, one block | Semantic graph projection per file. Top self time: `canonicalize` 17%, `emitCanonical` 16%, zod 14%, GC 9%, hashing 7%. Babel parse is about 2%. |
| Build application graph | 307 | Yes, 0.3 s | `createImmutableJavaScriptSemanticGraphSteps`: zod and ID checks. |
| Seal semantic graph | 1,086 | No | Digest and freeze steps yield. |
| Validate result | 288 | No | JSON value checks. |
| Hash Evidence | 380 | No | Digest steps yield. |
| Encode reply | about 70 | Short | Sizing the result for the stdio budget. |

Most of the first block is building the semantic graph for the file. Digests and schema checks take most of that time.

</details>

<details>
<summary>How I measured</summary>

- One MCP session per run, SDK 2.3.1 stdio client, default receive buffer.
- Server started as `node scripts/rea.mjs mcp`, like the repo's MCP tests.
- List tools, then one `binary_session` call to warm up the client checks.
- Ping every 250 ms during the call.
- A tap on both pipes logs the cancel note and any reply for the cancelled id.
- The server's own log line gives its stop time and status.
- After the call, wait for the server to go idle. Then check child processes and temp files, and make the next call.
- A small preload, in labelled runs only, logs SDK aborts and event loop stalls.
- A side process samples family RSS every 100 ms with a 2,304 MiB kill cap. It never fired.

</details>

<details>
<summary>Commands</summary>

```sh
git -C rea.git archive 8550913cda311e5340cf012b9c4afd622e36e35b | tar -x -C src-main
cd src-main && npm ci && npm run build:cached
# client.mjs is the harness script, available on request
( ulimit -c 0; timeout 1200 taskset -c 2,3 node client.mjs --root src-main \
  --fixture f1200/fixture --mode after-progress --cancel-ms 200 \
  --server-node-args --max-old-space-size=1536 --out result.json )
node --cpu-prof --cpu-prof-interval=1000 --max-old-space-size=1536 scripts/rea.mjs mcp
```

</details>

<details>
<summary>Test setup</summary>

- Box: Nobara Linux 44 (Fedora 44 base), Linux 7.2.9
- CPU: AMD Ryzen 9 5900X, 12 cores / 24 threads (runs pinned to 2)
- RAM: 32 GB DDR4-3600
- Node: 24.18.0
- Head / base: `8550913c` / 6.3.0 release
- Other: MCP SDK client and server 2.3.1, 1,536 MiB server heap

</details>

🤖 Generated with Claude Code (Opus 5.5) 🦊


## Comment 15 by user1 (2026-10-10)

Progress: #1402 finished 19/19 CI checks after the contributor merged it. #1410 is now merged (`4d8ef3f`), with all 19 final-head checks green; complete Evidence stayed identical in the controlled graph comparison. Its claim is narrower repeated family aggregation work, not whole-analysis throughput/token savings.

Prioritized contributor #1345 and pushed narrow follow-ups while preserving its commits. Final reviewed head is `d21ba97b`: caller-selected page bounds, API limitations/residual unknowns, recorded empty identity fields, actionable malformed-dossier details, CLI help/docs and simpler projection ownership. 34 focused regressions and full checking pass.

New real small-target verification used latest integrated main, a 16,784-byte source-owned ELF, Ghidra 12.1.4/JDK 21, verified JVM 512 MiB/two CPUs. Main CLI native-view rejection was reproduced; candidate CLI and public stdio MCP six-facet selection pass. Native full Evidence IDs match exactly across main CLI/candidate MCP; binary bytes are unchanged. Selected MCP results were 15,580–27,676 bytes versus 84,046 bytes complete, in 4–70 ms after ~91 s cold analysis. Family peak was 1,271,345,152 bytes. Small JavaScript CLI/MCP also produce the same Evidence ID with matching input choices. These are byte/behavior observations, not actual model-token measurements or broad provider coverage.

That runtime check exposed missing discriminator correction metadata. #1421 records the reproduced defect; ready PR #1425 fixes its shared owner with 49 passing focused tests and public CLI before/after reproduction. #1345 and #1425 are awaiting their current-head CI; no reviewers requested. #1247 discovery/cross-session work and this roadmap remain open.

## Comment 16 by user1 (2026-10-10)

Small-target follow-up completed on main `c29931ce`:

- #1410 merged after 19/19 final-head checks. Single-pass semantic family coverage preserves exact Evidence; the isolated aggregation measurement improved, while the end-to-end sample did not. No general throughput or token claim.
- #1345 merged after 19/19 final-head checks and real Ghidra 12.1.4 CLI/stdin MCP verification on a 16,784-byte source-owned ELF. Six selected native facets preserve parent/subject identity, API limitations, unknowns and text/structured parity. Observed selected responses were 15,580–27,676 bytes versus 84,046 bytes for the complete dossier. Cold analysis remained about 91 seconds; byte reduction does not establish model-token savings or faster provider startup. #1247 remains partly open for discovery and snapshot-backed reuse.
- #1425 merged after 19/19 final-head checks, closing #1421. Compiled CLI reproductions now retain actionable correction details for missing/unknown discriminators; 49 focused tests pass.
- #1368 merged after 20/20 final-head checks, including Real JavaScript recovery. Independently built main failed on an inert 180 KB deep-member-access source; the reviewed candidate succeeds via real public CLI and stdio MCP, retaining three distinct return owners and exact CLI/MCP Evidence identity. 202 focused tests pass, and the follow-up small analysis and ping work.
- #1414 remains ready and awaiting final-head CI at `4c08a7d3`. Review reproduced a wrong literal on a 1,218-byte nine-alias target because of its former eight-arrival cap. Main's #1390 fixed-point propagation correctly reports unknown. The contributor PR now retains main's runtime unchanged and adds meaningful loop/compiled-CLI regressions. Eight branches pass and nine/twelve fail before removal of the cap; all cases pass afterward. All 377 focused tests and full serial static checks pass; all 704 test files are discovered exactly once. Contributor history is preserved, and both fork workflows have been approved. No reviewers were requested.

After these merges, an independently rebuilt public stdio MCP at `c29931ce` passes the deep source, ordinary two-function source, ping/follow-up, and portable selected view from the earlier real Ghidra dossier. The latter is inline Evidence verification, not another live-provider run. Default complete Evidence and text/structured contracts remain intact. The broader #1065 work remains open.

## Comment 17 by user1 (2026-10-10)

#1433 is merged as `dc5af6d6` after all 19 final-head checks passed. Full discovery remains 139 tools; no default result or text/structured field was removed.

With the pinned SDK 2.3.1 default client and a real compiled stdio server, content/dialect-bound output-schema IDs reduce unchanged-catalog refreshes and same-client reconnects to **zero new Ajv compilations**. Initial discovery still compiles 118 distinct output schemas (21 shared-schema hits): 2,434.7 ms compilation within the first 2,743.6 ms call. Refresh calls measured 114.6/29.6 ms; these are individual two-CPU observations, not a general throughput or model-context claim. Schema changes, availability changes and reconnect correctness pass actual SDK regressions, and directory analysis → retained summary/module page → ping → close passes in both connections. Explicit schema IDs and relative external reference bases are preserved.

The remaining eager first-call cost is separately tracked upstream at modelcontextprotocol/typescript-sdk#2997. Discovery now measures 1,884,470 compact bytes because the IDs add metadata; context/tool-selection cost and result repetition under #723 remain open.

Recent #1345 real-Ghidra selected-facet verification and merges are recorded above. Large-file synchronous parsing/projection and eager graph capture still delay cancellation/ping; the real ASAR run at #1390 completes but observed a 19.17-second maximum ping delay, so completion does not establish T2 responsiveness. Windows first-analysis waiting remains a separate acceptance task. #1252 is being implemented by its contributor; I will avoid duplicating it. #1251 follow-up traced the existing `file_bytes` budget to hashing only and verified independent terminal/hash budgets through real CLI/MCP captures; the documentation and executable workflow are in #1440. #1065 remains open and #740 deferred.

## Comment 18 by user1 (2026-10-10)

Follow-up evidence for this batch:

- #1414 was withdrawn by its author in favor of #1390. The earlier eight-expansion cap produced a false complete literal on a tiny public CLI fixture; no cap was merged and the withdrawn PR will not be reopened.
- #1430 removes the redundant native macOS provenance copy. The real CLI/stdio MCP follow-up #1436 is now merged at `ce16f7bc`: all 19 final-head checks passed, including five native operations on a source-built macOS artifact with unchanged target bytes and CLI/MCP provenance parity. Default Evidence contracts remain intact.
- Independently reproduced #1428 on main using a 338-byte JavaScript target, reviewed existing #1437, and ran 336 adjacent/actual CLI/stdio MCP tests. Another maintainer merged that exact reviewed head. The unused-default precision gap observed in an extra control already exists on main; it is not a regression introduced by #1437.
- #1441 records a real CI teardown failure whose root cause remains unverified. Sixteen original-case local repetitions passed. Ready diagnostic PR #1443 retains the full incomplete stop reason and preserves ownership and partial-observation checks; it does not claim to fix the underlying cleanup failure.

Next existing contributor review: #1439, which defers optional Playwright and Git imports to their actual callers. I will compare the frozen latest-main build and candidate using public CLI workflows on a small target before accepting its performance claims.

## Comment 19 by user1 (2026-10-10)

Real Windows cold-start/recovery follow-up on a frozen `bb6fa1c6` snapshot, under the owned `D:\tmp\rea` test root:

- Windows x64 Node 22.19.0, bring-your-own Ghidra 12.1.4/JDK 21, freshly built 6.3.0 native controls. The source-owned 1,024-byte native PE has SHA-256 `732ec6083ae3b63bcbda33f2d0fd7e1a6539babade07cbdae4fc20d3394faf49`. The owning runner used two-CPU affinity, reduced priority and a configured 512 MiB Java heap; the guard did not capture a birth-matched Java affinity/heap observation, so that narrower child-process detail is not independently asserted. No unrelated tools were installed or upgraded.
- Actual pinned SDK stdio MCP, one connection: ordinary `binary_overview` hit `REQUEST_TIMEOUT` after **60,015 ms**. Ping remained responsive; `close_binary` succeeded in **646 ms**, then the same path/provider reopened on that connection. A caller-selected 240-second request deadline completed the cold retry in **163,025 ms**, reporting two procedures/two segments. The next overview took **18.7 ms**. The server's startup allowance was 300 seconds; it did not extend the client's deadline.
- The supplied progress token yielded only `binary_overview: started` before timeout, and started/completed for the successful retry. No intermediate import/auto-analysis progress was observed; those operation markers are not an analysis percentage or an automatic client-timeout extension.
- Across 218 pings, maximum measured wait was **544 ms**. Final close succeeded; input digest was unchanged; no owned Ghidra runtime root or birth-matched observed process-family member remained. Guard exit 0, 260.17-second wall time, 754,233,344-byte peak sampled family RSS, no resource/deadline stop. This is a small-target cold-start/recovery proof, not broad Windows provider or mutation coverage.

Remaining native usability work is therefore first-wait visibility and expensive-import reuse (#1048), rather than an unverified close/reopen recipe. Native cold-start progress is outside the contributor's process-capture progress scope in #1252.

#1440 is now merged after 19/19 final-head checks and #1251 is closed: existing whole-file hash budgets are independent of terminal-output retention and the documented CLI/MCP workflow verifies that boundary. Latest main also contains #1439 (CLI lazy optional imports) and #1434 (comparison-node indexing). Their narrow claims do not close large-file cancellation/responsiveness. Next I am independently reviewing existing contributor #1444 for repeated object-write complexity; all 20 current-head CI checks pass, with local/public workflow review still in progress. #740 remains deferred.

## Comment 20 by user1 (2026-10-10)

Current performance/usability follow-up, with latest main synchronized through `78e1308f`:

- **Repeated object-write complexity:** #1444 merged as `1ec490f3` after all 20 final-head checks, preserving contributor history. Independent review includes 327 adjacent cases, 57 actual CLI/stdio MCP alias/slot scenarios, 50,000 seeded old/new mutation-fold comparisons, and paired real Notion ASAR runs against frozen latest-main `e09cfe9b`. Both real runs retain the exact same Evidence and source digest. The candidate observation was 87.76 s versus 95.58 s; maximum ping still waited 17.74 s. These single observations support the narrow algorithmic change, not a T2 responsiveness or percentile claim.
- **Residual control-path blocking:** new #1462 isolates synchronous per-file analysis/projection and eager graph capture. It still reproduces after merged #1457/#1460: explicit cancellation ends the warmed client wait at 205.2 ms, while ping waits another 572.7 ms on the same 67,469-byte fixture. No cancelled Evidence is retained; follow-up analysis/close and input identity pass. Full ASAR control responsiveness is not claimed fixed by the context-hash cache.
- **Windows first-query recovery:** real native Windows SDK/Ghidra timeout → close → reopen → caller-selected longer-deadline retry → warm query succeeds, as recorded above. #1452 merged the measured workflow and its limitations (`c89c8f53`). First-wait progress and import reuse (#1048) remain; operation started/completed markers do not establish intermediate analysis progress.
- **Capture representation/usability:** #1450 compacts normalized rendered rows while retaining raw admitted PTY chunks. #1465 now corrects the restoration/Unicode/normalization guide; duplicate #1466 was closed in its favor. Independent actual public stdio capture, normalization and owned cleanup checks agree. No model-token savings or universal pad-to-columns reconstruction claim.
- **Next existing contributor review:** #1458 derives application graph IDs once while retaining full stored/untrusted graph checks. All 20 current-head checks pass; independent latest-main integration and public workflow verification are in progress. Its author reports no measurable end-to-end gain on real package analysis, so it is not a substitute for #1462.

Previously completed: #1433 removes repeated unchanged-catalog SDK compilations without reducing the full 139-tool inventory; SDK eager cold compilation remains upstream at modelcontextprotocol/typescript-sdk#2997. #1440 closes #1251 by documenting/testing the existing independent whole-file hash budget. #1345 selected native facets have real Linux Ghidra proof; #1247 discovery/snapshot reuse remains partly open. Windows DLL admission #1303 closes #1290; it does not add Windows mutation authority. #1443 preserves JADX cleanup failure diagnostics, while the root cause in #1441 remains unreproduced.

#1252 is still with its contributor (shared rate-limited CLI stderr/MCP-token reporter; no new PR seen at this refresh), and will not be duplicated. #1253 bounded child finalization and the private-bundle report #1387 remain distinct unresolved items. #740 stays deferred. #1065 remains open.

## Comment 21 by user1 (2026-10-10)

Independent maintenance update:

- #1439 is merged: pinned Linux Node 24/two-CPU interleaved CLI startup samples show a 25.2% median reduction, with unchanged help/default Evidence and actual Git/owned Chromium/stdio MCP checks. MCP still resolves Playwright at startup; no MCP browser-laziness or model-token saving is claimed.
- #1434 is merged after actual small-target comparison CLI/MCP identity/provenance checks. Tiny-target timings did not establish a speedup; the larger benchmark remains contributor evidence.
- #1448 fixes the combined-main duplication gate by reusing existing comparison fixtures, without changing thresholds/exclusions. #1443 then integrated current main and is merged after19/19 final-head checks. The original #1441 cleanup root cause remains unreproduced; the new assertion preserves its typed reason.
- The doctor investigation exposed a correctness bug, not a measured speedup. #1461 is merged after19/19 exact-head checks and closes #1454: a schema-invalid production probe is now rejected while retaining initialized server/full inventory. The meaningful stdio regression fails on original main and passes the fix; all9 doctor/help tests and full serial static checks pass. Valid doctor reports remain byte-identical at1593 bytes, and an actual74-byte CLI/MCP target preserves default Evidence, source digest, text/structured parity and ping. No deep-analysis-engine or model-token claim is implied by this protocol test.
- Reviewed #1457 independently before it was merged by another maintainer. Actual1567-byte/two-file latest-main-control CLI/MCP Evidence is byte-identical (315871 CLI bytes), with unchanged116 nodes/74 relations/6 unknowns/9 contexts. The actual compiled registry on3 production contexts has interleaved10000-fact medians208.75→80.98ms. This validates the registry hotspot, not whole-product or token savings; Obsidian was not repeated.
- #1450 was merged externally. Independent actual55-byte Linux PTY CLI/MCP capture preserves original admitted bytes, serialized content, source digest/parity/ping and owned cleanup. For the same identity-normalized capture, dropping rendered padding reduces structured JSON8517→6612 bytes (~22.4%). Actual CLI comparison explicitly rejects old/new line-format contracts. Expanded normalization and combining Unicode also disproved the universal pad-to-columns restoration recipe; #1464 records that, and own docs follow-up #1465 is now merged after the applicable docs-only checks.

Continuing with existing #1438/#1245: latest-main integration conflicts with the Windows fixture generator. Local resolution preserves contributor EXE bytes and main DLL bytes exactly, and scopes EXE-only compact-reference controls correctly. Source/schema integration checks are in progress; the contributor's actual Windows Ghidra runs remain attributed contributor evidence, not an independent local engine claim. All our Git identities use verified GitHub noreply addresses; no reviewers requested.

## Comment 22 by user1 (2026-10-10)

#1458 is now merged as `934ffd28` after all 20 original final-head checks. Independent local integration with main passes 46 focused cases (including real public CLI/stdio MCP) and complete serial static checks. Interleaved controlled comparison results are byte-identical: 4,000 modules measured 2,831–2,874 ms before and 2,288–2,295 ms after. This is a synthetic comparison observation, not a claim of general analysis throughput, T2 responsiveness or model-token savings.

The rebuilt integration is production-source-identical to frozen main `934ffd28` through #1457/#1458. A fresh real full Notion ASAR workflow still observes **13,078 ms maximum ping wait** and preserves the exact complete Evidence `ev_8b49aebfa361929c6c2b206271260bf2851a55e729884215b8f87fbb4ad8b490`. Default discovery remains 139 tools. Typed framing recovery, retained summary/modules, feature trace, malformed distinct-input check, subsequent ping, close, expired selection and unchanged target bytes all pass. Guard exit 0 and 1,897,279,488-byte peak sampled family RSS.

The latest analysis observation was 163.45 s. A same-current-environment frozen `439bc1a5` control also varies substantially from its earlier run: 148.58 s / 36,265 ms max ping, same Evidence/input, guard exit 0 and 1,690,976,256-byte peak RSS. Phase costs vary; these single runs are not used to assign a throughput regression to one merge. They confirm that multi-second control pauses remain; #1462 now carries the latest full-workflow proof.

Recent issue/PR refresh: #1262 remains closed; #1251 and #1290 are closed; #1252 is still being implemented by its contributor, with no PR seen at this refresh. #1247 is partially fulfilled by merged #1345 and remains open for discovery/snapshot reuse. #1048 and upstream SDK #2997 remain open. New #1477 proposes removing exact duplicate NIB display attributes and still needs contract/provenance and applicable final-head review; its real app byte figures are contributor evidence. #1438 is under the other maintainer's active review. #740 remains deferred and #1065 remains open.

Later main refresh: `7296f2b5` adds #1473 (the artifact graph remains once in nested inventory Evidence) and #1474 (semantic node/relation identifier descriptions move into the schema). #1474 explicitly changes relation IDs and strict old-Evidence compatibility; the identical Evidence measurements above apply to the frozen pre-1474 pair. These new payload changes were merged by another maintainer; I am checking their adjacent actual current-MCP behavior without attributing their real-app measurements as independent evidence.

## Comment 23 by user1 (2026-10-10)

Maintenance update: #1456 is merged after all 22 applicable checks passed on `561877ad`. Review found and fixed two additional boundary problems: split/join changed the admitted empty-pattern behavior, and silently changing replacement semantics made historical captures compare as if they shared one contract. Literal replacements now preserve the empty-pattern boundaries, and captures with custom patterns explicitly version the replacement semantics. Legacy/new comparisons require recapture; no-pattern contracts are unchanged.

The merged five changed files are byte-identical to the reviewed head. Main advanced concurrently, so I also compiled current main `7a56fe62` and repeated the actual public CLI plus production SDK stdio MCP workflow on a source-owned 28-byte process target: literal dollar tokens, empty pattern, retained raw output/caller patterns, legacy comparison refusal, current/current comparison, owned cleanup, text/structured parity and subsequent ping all pass. This is Linux PTY verification, with no model-token or general throughput claim.

Independent verification of merged #1479 also establishes 1,958 placeholder descriptions removed from the actual 139-tool SDK catalog while retaining all other tool fields and schema validity. Summed input-schema JSON fell 13.8%; a cl100k_base reference count fell 10.5%. Those are catalog/reference-token measurements, not actual model billing or tool-selection quality. Current #1438 has all 19 applicable checks green and is still awaiting the requested contributor tiny-EXE Ghidra result on its current head. #1065 remains open.

## Comment 24 by user1 (2026-10-10)

Maintenance update: #1483 is merged as `3cd80cbb` after 23/23 checks and actual post-merge 84-byte CLI/SDK MCP capture verification. The delayed-observer control avoids queued stale status while preserving final cleanup delivery and complete Evidence.

#1527 is merged as `c73cf0ab` after 19/19 checks. Independent runtime reproduction found duplicate output-schema IDs stopping both native verifiers; the consumer audit also found and fixed the Electron registration site. Fresh merged-main build and actual 44-byte JavaScript CLI/SDK MCP verification pass, as do native catalog-startup and exact Electron registration controls on 139 tools/118 distinct output IDs. Full native-engine and full Electron app workflows remain explicitly outside this local scope. Both contributor patches/authors are preserved.

Completed owned worktrees/build outputs were removed normally after verification; about 797 MiB has been reclaimed in this cleanup batch. No owned build is currently retained. Branches, small reproduction inputs/results and failed diagnosis receipts remain recoverable; root/shared dependencies and other workspaces were preserved. The iterative maintenance goal continues; #1438 still awaits its requested fresh native confirmation.

## Comment 25 by user1 (2026-10-10)

2026-10-10 follow-up, with current main refreshed after each reviewed merge:

- #1539 fixed the independently reproduced wide receiver-return argument-limit failure (#1538): public CLI/stdio MCP and 18 complete-IR comparisons passed, followed by 20 successful final-head checks. #1538 is closed. This does not establish a fix for the private exit-134 report #1387.
- #1483's bounded capture progress update is merged, including the SDK cancellation-test follow-up. #1252 is closed; Linux real-child CLI/SDK boundary checks passed, with Windows PTY/macOS real capture outside the independent scope.
- #1545 is merged after 202 focused tests, static checks, 30 complete-IR comparisons, four public real-ASAR workflows and 20 successful final-head CI checks. Complete Evidence identity is preserved. In the two constrained Linux observations per revision, main's longest sampled ping waited 1.24/4.71 s and the candidate's waited 0.55/0.94 s. Analysis wall time varied enough that no general throughput claim is made. Full results: https://github.com/morluto/rea/issues/1462#issuecomment-6097475211 . #1462 remains open.
- Real Ghidra native collection coverage now includes all 15 facets and separately nonempty parameter/parameter-use rows, exact CLI/MCP page identity, stable run identity, close/expiry/input identity and cleanup. #1247 still needs discovery, snapshot-backed cross-session reuse and oversized-source acceptance: https://github.com/morluto/rea/issues/1247#issuecomment-6097329985 . No independent real Hopper or Windows native-page proof is claimed.
- #1550 repairs the native verifier's concrete loss of caller-selected Node heap options (#1548), after actual child-boundary checks, static checks and 19 successful final-head checks. The full Ghidra verifier still hit the existing 2304 MiB total family-RSS guard; preserving the Node option alone does not bound concurrent verifier processes. #1548 is closed, with that limitation explicit in the PR.

Remaining priorities: #1462's remaining blocking stages; upstream SDK cold preparation issue modelcontextprotocol/typescript-sdk#2997; #1048 pre-imported Ghidra project reuse/first-wait usability; the remaining #1247 native reuse/oversized workflow; #1253 bounded child finalization. #1387 and #1441 remain unverified rather than assumed fixed. #740 remains deferred.

Cleanup: approximately 638 MiB of our obsolete build/cache/runtime/interrupted-verifier artifacts has been removed. Compact exact-digest reports and reproduction inputs remain. Original samples/BYO tools, protected files and unrelated maintenance worktrees were preserved.

## Comment 26 by user3 (2026-10-10)

One work-item suggestion for this roadmap, scoped to transports.

Motivation: the goal here is responsive, reliable MCP analysis, but stdio is currently the only server transport, and it requires the client to spawn a local process. Agents running in containers or on remote machines often cannot do that, so they cannot use REA at all today even though the analysis workflow itself would suit them.

Suggestion: offer a streamable HTTP transport alongside stdio, with an optional auth token for that transport. Same tool catalog, same contracts, stdio stays the default and remains fully supported. The security boundary for the HTTP listener (bind scope, token handling) is a design decision that belongs to this roadmap rather than something to assume in advance.

Happy to help scope or implement whichever slice the roadmap wants first if this fits.

## Comment 27 by user1 (2026-10-10)

Current main is `8c47a9ce`; #1557 merged after all20 exact-final-head checks passed. Receiver/reference/Electron classification scans now cooperate with the existing analysis checkpoints; #1462 remains open for parsing and other long semantic steps. Independent real-ASAR complete Evidence identity,30 IR cases,CLI/SDK cancellation/recovery and162 post-main-integration tests passed.

New public Claude Code2.1.296 memory case: #1563. Verified exact npm artifact and Bun module table,2,589 modules/~47.3MiB contents; identified shareable4.54MiB member. Full tree on exact merged main still fatally exhausts old-space1024MiB (201.69s, family peak1356345344 bytes,zero JSON bytes), without external guard intervention. Isolated member fatally exhausts768MiB in current CLI and actual139-tool SDK/MCP server; MCP process dies, tool rejects CONNECTION_CLOSED and next ping is disconnected. Published6.3.0 independently reproduces the isolated failure. A production-domain diagnostic completes parsing/classification/static scanning and fails during semantic analysis; finer allocation ownership remains open. Single-member1024MiB completes but full tree does not: it is not a full-input workaround. All2,589 source hashes remain unchanged.

#1563 carries bug/performance/P1/domain/CLI/MCP labels and exact public extraction offsets/hashes. This does not establish the original poster's heap/REA version or close private-input #1387. Removed downloaded native carrier/tarball, video intermediates, obsolete release runtime and duplicate sample; retained compact receipts and the extracted producer input for the fix. Next user-requested work is review and actual install/runtime verification of #1359; #740 remains deferred.

## Comment 28 by user1 (2026-10-10)

After accepting #1537 and #1378, I independently rebuilt their merged main revisions and repeated the actual small-target public CLI/SDK stdio MCP workflows. #1537 preserves the complete returned-reference result while reducing the directly counted property candidates in the fixture; #1378 fixes selected archive traversal with a real unrelated EACCES sibling, preserving the raw input path/digest and numeric Evidence. Their exact-head CI gates and postmerge probes passed.

#1393 is also merged after 20/20 exact-head checks. Freshly rebuilt merged main `649661dc` passes the same independent 327-byte public fixture: four media-hint false preload nodes/edges disappear, with all remaining result content and provenance preserved except derived graph IDs/findings count. Its full CLI output is 69,582 -> 57,910 bytes and MCP reply 145,962 -> 121,490 bytes. 65 relevant tests and all local gates pass. These fixture byte counts are not billed-token or general throughput estimates.

Completed owned worktrees/builds are normally removed after postmerge verification. Shared dependencies, other workers' files, source branches and proof/failure receipts remain. This does not establish native Electron runtime or Windows/macOS behavior from the Linux public probes. The bounded-resource maintenance and remaining output/Evidence work continue under this roadmap and #723.

The completed cleanup now totals 911.6 MiB and 28 normally removed owned worktrees, with zero current owned builds retained. Next candidate #1560 is only a metadata lead so far: its advertised-input-example/catalog size claim still needs independent source review and an actual latest-main SDK/small-target reproduction on a new branch.

## Comment 29 by user1 (2026-10-10)

Completed the user-requested review and actual Frida installation/runtime verification for #1359 at `4e766550`. [Eight inline findings and verification details](https://github.com/morluto/rea/pull/1359#pullrequestreview-5479514773) are published as changes requested.

Real native Frida 17.23.2 works through the PR's Linux CLI native-function hook and Linux/Windows persistent SDK MCP workflows. The one-shot MCP workflow still returns an output-validation error on both hosts. Other reproduced issues concern availability, script-message provenance, cancellation retention/lifecycle facts, remote cleanup retry ownership, and optional-absent source builds; the keepalive-unit mismatch is confirmed from pinned producer source. The existing 42 focused tests and static checks pass despite these gaps. Remote removal failure used a production adapter seam; macOS and real remote/auth flows remain unverified. Windows online npm was denied `EACCES`, so the Windows runtime proof used verified official offline components and exactly matching existing dependency versions.

Main was refreshed to `bddddccd` and its runtime build passed within the 2304 MiB family-RSS budget. The #1563 memory reproducer remains verified at its recorded exact `8c47a9ce`/published 6.3.0 baselines; this review does not establish a memory fix on the newer main. #1565 is a related resource-limit proposal.

Removed this review's owned installed components, worktree/build outputs, and archives: 343,422,960 logical bytes (~328 MiB), including 130 Windows junctions removed without touching shared dependencies. Compact reproduction reports/scripts and original PR history are retained. No owned heavy lane remains. #1065 remains active and #740 remains deferred.

## Comment 30 by user1 (2026-10-10)

Current maintenance checkpoint: main is integrated through `c1217e71`; #1601 is at `03994825c118ced5eef90d62d5757c49d76147bd`. The allocation changes and independent ancestry-cache follow-up are implemented and verified; final-head CI is still running, so the PR is not merged yet. The subsequent cache fix addresses a measured repeated-ancestry regression while retaining on-demand allocation.

Real public Claude Code 2.1.296 input remains the decisive memory case. The 4,762,637-byte member completes production domain semantics at 768 MiB with unchanged complete IR (256,300,420 bytes, SHA256 `c109f190e1fb1719b73705096730bf4876338d191a9a07d88e3f6eaed019df04`). Actual 170-tool pinned-SDK MCP at 1024 MiB passes retained-result selected views, exact-node trace, close/stale-reference, next analysis and ping. The full 2,351-file CLI still exits 134 at the same member at 1024 MiB. #1563 remains open; details: https://github.com/morluto/rea/issues/1563#issuecomment-6100488689 . No general throughput or billed-token improvement is claimed.

The requested #1359 review and actual Linux/Windows component installation/runtime testing are complete: https://github.com/morluto/rea/pull/1359#pullrequestreview-5479514773 . The original head `4e766550` is unchanged and still has 8 findings, including 2 P1 findings, with CHANGES_REQUESTED. Windows work was under `D:\tmp\rea`; remote-server/macOS proof gaps remain explicit. Installed private components/builds were cleaned as previously reported.

Newly verified Git import regression #1609 was filed with labels, then closed after independently verifying the existing main repair through the actual CLI and real Git/worktree boundaries. Streaming JSON's invalid-input assertion was stale; valid oversized and true bounded-memory cases pass. Main's snapshot-stream cleanup repair also passes all 33 JADX subprocess-boundary cases locally; this is not new real JADX verification.

Latest remaining status: #1462 is CLOSED; upstream typescript-sdk #2997, #1563, #1565 and private-bundle #1387 remain OPEN. #1253 now has PR #1583, which still needs independent Linux runtime review. #1048/#1247/#1441 retain the previously stated proof gaps. #740 remains deferred. This broad roadmap is not complete.

This continuation cleaned 5,515,507 logical bytes of owned duplicate/intermediate files; later single-module reruns used a hardlink instead of another payload copy, and that alias is now removed. The original extracted sample, compact receipts and useful shared runtime remain. All 2,589 original extracted file digests match; protected files and other worktrees were preserved.

## Comment 31 by user1 (2026-10-10)

#1601 is merged as `b28c0337`: all 20 final-head checks passed, including full CI and real JavaScript recovery. The allocation and lexical-scope cache changes preserve the separately recorded semantic identities and contributor follow-up history. Main's #1618 and #1616 maintenance/cleanup fixes are also merged; the overlapping test-only #1617 was closed as superseded.

The complete original public-memory case still fails after the merge. Fresh main `b28c0337`: real CLI at 1,024 MiB exits 134 with zero stdout; real 170-tool MCP at 768 MiB loses the connection and cannot answer the next ping or small analysis. All 2,589 source digests remain unchanged. #1563/#1565 need a bounded analysis and representation boundary; the diagnostic worker experiment is not a product fix. #1610 remains blocked by the actual full-directory and below-cutoff reproductions.

Requested #1359 installation/runtime review is complete on Linux and Windows at unchanged `4e766550`: basic native CLI and persistent MCP workflows run, but 8 findings including 2 P1 defects require changes. Review: https://github.com/morluto/rea/pull/1359#pullrequestreview-5479514773 . Windows work stayed under `D:\tmp\rea`; installed review/build copies were cleaned. macOS and real remote-device behavior remain unverified.

#1253's #1583 has a new head `1cb45255` and conflicts with current main; independent Linux runtime verification is still pending. SDK2997, #1048, #1247, private #1387 and real-JADX #1441 retain their previously recorded gaps. #1462 is closed; #740 remains deferred.

Owned temporary checkouts, synthetic inputs and build/component copies were cleaned. Original reproducer inputs, compact receipts, useful runtime/caches and shared dependencies remain. #1065 remains active.

