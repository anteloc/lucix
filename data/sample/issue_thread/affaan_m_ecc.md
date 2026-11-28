# [ECC 2.0] Agent orchestrator — lead agent coordinating 2-20 teammates

## Issue by user1 (2026-03-31)

**Overview**
Orchestrator pattern where a lead agent coordinates multiple teammate agents, delegates tasks, monitors progress, and merges results.

**Requirements**
- Lead agent spawns and coordinates 2-20 teammate agents
- Agents communicate via structured message passing (not file conflicts)
- Kanban-style task delegation and handoff
- Agents can delegate to each other without human intervention
- Orchestrator auto-merges worktrees when agents complete
- Human can jump into any session while others continue

**References**
- Claude Code: AgentTool, TeamCreateTool, SendMessageTool
- Hermes: delegate_tool.py, mixture_of_agents_tool.py

## Comment 1 by user1 (2026-04-07)

Shipped another ECC 2.0 orchestrator groundwork slice on main in 27b8272.

This adds the first real inter-session messaging substrate instead of leaving the existing messages table/comms enum dormant:
- CLI support for ecc messages send ... and ecc messages inbox ...
- persisted session message records with unread-count queries and mark-read behavior
- dashboard inbox visibility for the selected session
- inbox counts surfaced in the sessions table / attention queue

Validation: cd ecc2 && cargo test (46 passed; 0 failed).

This is still operator-visible messaging, not a full autonomous orchestrator yet, but it gives #1046 a concrete substrate for delegation, query/response, and completion signaling between sessions.

## Comment 2 by user1 (2026-04-07)

Follow-on ECC 2.0 orchestrator slice shipped on main in cd57c17.

New sessions can now inherit structured handoff context at creation time instead of only copying a task string:
- `ecc start ... --from-session <id>` sends a `TaskHandoff` message from the source session into the new session
- dashboard quick-spawn (`n`) now also emits a structured handoff from the selected session

That means the messaging substrate from 27b8272 is no longer passive storage only; it is now part of the actual session creation flow.

Validation stayed green: `cd ecc2 && cargo test` (`47 passed; 0 failed`).

## Comment 3 by user1 (2026-04-07)

Another ECC 2.0 orchestrator slice is now on main in 8fbd89b.

There is now a first-class delegated spawn path instead of forcing operators to compose lower-level commands manually:
- `ecc delegate <from-session> --task ... --agent ...`
- `ecc start ... --from-session <id>`
- dashboard quick-spawn (`n`) now sends a structured handoff automatically

Together with 27b8272 and cd57c17, the product now has:
- persisted inter-session messages
- unread inbox visibility in the TUI
- CLI send/inbox commands
- structured handoffs during session creation
- a dedicated delegated-session command

Validation remains green: `cd ecc2 && cargo test` (`48 passed; 0 failed`).

## Comment 4 by user1 (2026-04-07)

Another ECC 2.0 orchestrator slice is live on main in 0eb3121.

This one adds lineage visibility inferred from `task_handoff` messages:
- `ecc status <session>` now surfaces parent/child delegation context
- the TUI selected-session metrics now show `Delegated from ...` and recent delegate children
- lineage is inferred from the message trail instead of introducing a new speculative graph schema

So the current progression on main is now:
1. 27b8272 — message substrate + unread inbox state
2. cd57c17 / 8fbd89b — handoff-aware spawn and dedicated delegation flows
3. 0eb3121 — parent/child lineage visibility in status + TUI

Validation remains green: `cd ecc2 && cargo test` (`49 passed; 0 failed`).

## Comment 5 by user1 (2026-04-07)

Another ECC 2.0 orchestrator slice is live on main in e83ecfd.

This adds a real lead-session coordination surface instead of leaving delegation spread across individual status views:
- new `ecc team [session] --depth <n>` command
- delegated children are grouped into a simple board by state
- the board traverses the `task_handoff` lineage tree instead of inventing a separate orchestration schema

So `#1046` now has:
- session messaging primitives
- handoff-aware spawn/delegate flows
- lineage visibility in status/TUI
- a delegated team board for lead-session coordination

Validation remains green: `cd ecc2 && cargo test` (`51 passed; 0 failed`).

## Comment 6 by user1 (2026-04-07)

Another ECC 2.0 orchestrator slice is live on main in 5bff920.

This adds the first actual assignment policy on top of the delegation substrate:
- new `ecc assign <lead-session> --task ... --agent ...`
- routing policy prefers reusing an idle delegate first
- if the lead's team still has capacity, it spawns a new delegate instead of piling onto a busy one
- only when the team is already at capacity does it route work onto an existing active delegate

This is the first step from "delegation mechanics" toward an actual orchestrator policy layer.

Validation remains green: `cd ecc2 && cargo test` (`54 passed; 0 failed`).

## Comment 7 by user1 (2026-04-07)

Shipped another ECC 2.0 orchestrator slice on `main` in `05512f6`.

What landed:
- dashboard `a` now routes follow-up work from the selected session through the real `assign_session(...)` policy
- assignment now selects the routed assignee session immediately after dispatch
- selected-session metrics now surface team capacity/state directly (`Team n/max | idle | running | pending | failed | stopped`)
- hardened the manager test helper timing that was causing rare runner-file races during assign/resume tests

Validation:
- `cd ecc2 && cargo test`
- `55 passed; 0 failed`

This is the first TUI-native operator action on top of the assignment policy rather than just the CLI surface.

## Comment 8 by user1 (2026-04-07)

Another ECC 2.0 TUI operator slice is now on `main`.

New commits:
- `05512f6` `feat: add ecc2 dashboard assignment controls`
- `7afc689` `feat: surface ecc2 operator action feedback`

What changed:
- dashboard `a` now dispatches follow-up work through the real assignment policy
- selected-session metrics now show team capacity/state before dispatch (`Team n/max | idle | running | pending | failed | stopped`)
- the dashboard status bar now surfaces the last operator action outcome (spawned, assigned, stopped, resumed, cleaned, deleted, or failure)

Validation stayed green:
- `cd ecc2 && cargo test`
- `55 passed; 0 failed`

At this point the operator loop is no longer CLI-only: you can inspect team load, route work, and immediately see what the system just did from inside the TUI.

## Comment 9 by user1 (2026-04-07)

Another ECC 2.0 orchestration policy slice is on `main` in `8ff5e73`.

What changed:
- assignment is now inbox-aware, not just state-aware
- a delegate only qualifies as a clean idle-reuse target when it is idle **and** has no unread backlog
- if an idle delegate is already backed up and the team still has capacity, ECC now spawns a fresh delegate instead of piling more work onto the backed-up one
- when ECC must reuse an active or backlog-carrying delegate, it now prefers the least-loaded option by unread count

Validation:
- `cd ecc2 && cargo test`
- `56 passed; 0 failed`

This is the first real message/backlog-sensitive routing policy layer, not just basic state-based reuse/spawn heuristics.

## Comment 10 by user1 (2026-04-07)

Another ECC 2.0 orchestration slice is on `main` in `7622973`.

What landed:
- new `ecc drain-inbox <session>` command
- ECC can now fan unread `task_handoff` messages from a lead session inbox out through the assignment policy in one operator action
- only processed handoff messages are marked read
- drain routing is compatible with both the current structured message payloads and the older flat legacy handoff payload shape

Validation:
- `cd ecc2 && cargo test`
- `58 passed; 0 failed`

This is the first message-driven coordination path where inbox backlog is not just observed or scored — it can be actively drained into the delegate pool.

## Comment 11 by user1 (2026-04-07)

Another ECC 2.0 operator-surface slice is on `main`.

New commit:
- `df3ac98` `feat: add ecc2 dashboard inbox drain action`

What changed:
- the TUI now exposes inbox draining directly on the selected lead session
- new dashboard key: `i`
- operators can fan unread task handoffs out through the delegate pool without dropping to the CLI
- the operator note/status bar reports whether handoffs were drained or whether the selected session inbox was already clear

Validation:
- `cd ecc2 && cargo test`
- `58 passed; 0 failed`

At this point both routing and inbox fanout exist at the operator surface, not just in CLI subcommands.

## Comment 12 by user1 (2026-04-07)

Another ECC 2.0 orchestration policy slice is on `main` in `2d5d0e5`.

What landed:
- new `ecc auto-dispatch` command
- new config knobs:
  - `auto_dispatch_unread_handoffs`
  - `auto_dispatch_limit_per_session`
- ECC can now sweep unread task-handoff backlog across multiple lead sessions in one pass, rather than draining one lead inbox at a time
- the sweep clears the original lead backlog while routing work into the delegate pool through the same assignment policy

Validation:
- `cd ecc2 && cargo test`
- `60 passed; 0 failed`

This is the first multi-lead backlog coordination pass. The next logical step is to let the daemon run that pass when the config opt-in is enabled, so the policy becomes proactive rather than operator-triggered.

## Comment 13 by user1 (2026-04-07)

Another ECC 2.0 orchestration milestone is on `main` in `e567dc3`.

What landed:
- the daemon now runs the backlog sweep pass when `auto_dispatch_unread_handoffs = true`
- that pass uses the same inbox-aware assignment policy already shipping in the operator and CLI surfaces
- new daemon tests cover both disabled/no-op behavior and enabled routed-count reporting

Validation:
- `cd ecc2 && cargo test`
- `62 passed; 0 failed`

This is the first proactive coordination path in ECC 2.0. Backlog routing is no longer only operator-triggered; it can now run continuously behind an explicit opt-in config gate.

## Comment 14 by user1 (2026-04-07)

Shipped another ECC 2.0 orchestrator slice on main in `05ef8df`.

What landed:
- dashboard-global auto-dispatch with key `g`
- TUI now runs the same `auto_dispatch_backlog(...)` path as the CLI
- operator note reports either:
  - `auto-dispatched N handoff(s) across M lead session(s)`
  - or `no unread handoff backlog found`
- added a dashboard regression test for the empty-backlog path

Validation:
- `cd ecc2 && cargo test`
- `63 passed; 0 failed`

This means ECC 2.0 now supports both:
- operator-triggered global backlog sweep from the CLI (`ecc auto-dispatch`)
- operator-triggered global backlog sweep directly from the dashboard (`g`)

Next logical step is making the dashboard show global backlog pressure more explicitly and/or exposing daemon auto-dispatch state so the operator can tell whether backlog is being handled manually or proactively.

## Comment 15 by user1 (2026-04-07)

Shipped another ECC 2.0 dashboard/operator slice on main in `ef2820f`.

What landed:
- selected-session metrics now show global unread task-handoff pressure:
  - lead session count
  - total unread handoff count
- metrics also show whether daemon auto-dispatch is enabled ( / )
- this gives the operator immediate context on whether backlog is being handled manually or proactively before they assign or sweep work

Validation:
- `cd ecc2 && cargo test`
- `63 passed; 0 failed`

At this point the dashboard exposes:
- selected session state
- delegate/team state
- selected inbox
- selected worktree diff summary
- per-lead inbox drain
- global auto-dispatch action
- global backlog pressure + daemon auto-dispatch status

Next best step is to make the dashboard capable of toggling or previewing dispatch policy rather than only surfacing its current state.

## Comment 16 by user1 (2026-04-07)

Shipped another ECC 2.0 operator slice on main in f450a14.

What landed:
- selected-session metrics now preview the next routing decision before dispatch
- the dashboard shows whether the current policy would:
  - reuse an idle delegate
  - spawn a new delegate
  - reuse an idle delegate with backlog
  - reuse an active delegate with backlog
- this uses the same team state and unread-count signals the assignment path already relies on

Validation:
- cd ecc2 && cargo test
- 63 passed; 0 failed

At this point the TUI gives the operator:
- team state
- inbox state
- worktree/diff state
- global backlog pressure
- daemon auto-dispatch status
- per-lead and global dispatch actions
- next-route preview before assignment

Next best step is taking that preview information and turning it into stronger automatic coordination rules instead of only operator guidance.

## Comment 17 by user1 (2026-04-07)

Shipped another ECC 2.0 coordination-policy slice on main in 349d3a0.

What landed:
- new CLI command: `ecc rebalance-team <session>`
- ECC can now move unread handoffs off a backed-up delegate onto clearer team capacity for the same lead
- rebalancing is conservative:
  - it only reroutes when there is obviously better capacity available
  - it rechecks capacity per message so it does not keep redispatching once the team state changes
  - it does not blindly duplicate work onto the same overloaded delegate

Validation:
- `cd ecc2 && cargo test`
- `65 passed; 0 failed`

This is the first real coordination step beyond assignment/drain/sweep:
- assign = route one new task
- drain = route one lead inbox
- auto-dispatch = sweep many lead inboxes
- rebalance-team = repair uneven delegate load within an existing team

Next best step is surfacing rebalance controls inside the dashboard/operator flow so the lead can repair a noisy team without dropping to CLI.

## Comment 18 by user1 (2026-04-07)

Shipped another ECC 2.0 operator-surface slice on main in bde186d.

What landed:
- dashboard rebalance action on key `b`
- selected lead can now rebalance backed-up delegate inboxes directly from the TUI
- operator note reports either:
  - `rebalanced N delegate handoff(s) for <lead>`
  - or `no delegate backlog needed rebalancing for <lead>`
- help/status bar updated accordingly

Validation:
- `cd ecc2 && cargo test`
- `66 passed; 0 failed`

ECC 2.0 operator surface now supports:
- assign one task
- drain one lead inbox
- auto-dispatch global backlog
- rebalance uneven delegate backlog
- all from either CLI or dashboard for the main paths

Next best step is letting the dashboard/operator surface expose or toggle dispatch policy instead of just executing the current defaults.

## Comment 19 by user1 (2026-04-07)

Shipped another ECC 2.0 operator/policy slice on main in a730948.

What landed:
- dashboard policy toggle on key `p`
- toggles `auto_dispatch_unread_handoffs`
- persists the setting to `~/.claude/ecc2.toml`
- operator note confirms the saved state and file path
- config now has a tested save path (`Config::save`, `Config::save_to_path`)

Validation:
- `cd ecc2 && cargo test`
- `67 passed; 0 failed`

That means ECC 2.0 now has a real policy control loop:
- execute dispatch/rebalance actions
- preview routing decisions
- see backlog pressure
- persist the daemon auto-dispatch policy from the dashboard itself

Next best step is exposing more dispatch policy knobs in the operator surface instead of only the on/off toggle.

## Comment 20 by user1 (2026-04-07)

Shipped another ECC 2.0 policy-control slice on main in 098b773.

What landed:
- dashboard keys `,` and `.` now decrease/increase the auto-dispatch limit per lead
- the limit persists through `Config::save()` to `~/.claude/ecc2.toml`
- selected-session metrics now show:
  - global backlog pressure
  - auto-dispatch on/off
  - current per-lead limit (`@ N/lead`)
- status/help bar updated for the new controls

Validation:
- `cd ecc2 && cargo test`
- `67 passed; 0 failed`

ECC 2.0 now exposes from the dashboard:
- policy on/off (`p`)
- policy limit (` , / . `)
- action execution (`a`, `b`, `i`, `g`)
- route preview and backlog pressure in the metrics pane

Next best step is moving beyond a single limit knob into richer routing policy controls or proactive daemon/operator coordination rules.

## Comment 21 by user1 (2026-04-08)

Shipped another ECC 2.0 coordination slice on main in a7bfe82.

What landed:
- daemon now runs an automatic team-rebalance pass after auto-dispatch when the policy is enabled
- new manager helper: rebalance all eligible lead teams in one pass
- rebalancing stays conservative:
  - only reroutes when better capacity exists
  - rechecks capacity per message as team state changes
- added daemon-level tests for auto-rebalance aggregation/no-op behavior

Validation:
- `cd ecc2 && cargo test`
- `69 passed; 0 failed`

This means ECC 2.0 now does more than route new backlog:
- it can proactively repair uneven delegate load during daemon heartbeats
- dispatch + rebalance can now both happen without explicit operator intervention when policy is enabled

Note: I attempted a detached tmux capture smoke pass for the TUI during this slice, but the alternate-screen dashboard did not yield a reliable headless capture under detached tmux. The code/test path is green; for future visual checks the better path is an attached terminal/session capture instead of detached tmux.

## Comment 22 by user1 (2026-04-08)

Shipped another ECC 2.0 orchestration slice on `main`:

- persist latest daemon dispatch/rebalance pass into the state store
- surface that daemon activity in the dashboard metrics pane
- added store + daemon + dashboard coverage for the new path
- tightened the flaky resume runner test to wait for argv flush before asserting

Validation this pass:
- `cargo test` -> 73 passed
- tmux smoke launch kept a live `ecc-tui` pane (`list-panes` showed `smoke:1.1 ecc-tui`)
- pane capture is still blank under alternate-screen tmux capture, so runtime verification signal here is launch survival rather than text snapshot fidelity

Commits:
- `a7bfe82` auto-rebalance daemon pass
- next slice pending after this comment: stronger auto-coordination rules on top of the now-visible daemon loop

## Comment 23 by user1 (2026-04-08)

Shipped another ECC 2.0 operator slice on `main`:

- added `ecc rebalance-all` CLI command
- added dashboard global rebalance action on `B`
- updated operator help/footer so global dispatch and global rebalance are both explicit controls
- added CLI parse coverage + dashboard clear-path coverage

Validation this pass:
- `cargo test` -> 75 passed
- live tmux smoke launch still stayed up (`tmux has-session` -> 0) after the new control landed
- launch log still has warning noise from other unused-code paths, but the dashboard process survives startup

This keeps the operator surface symmetric now: global dispatch and global rebalance are both explicit, not half-daemon-hidden.

## Comment 24 by user1 (2026-04-08)

Shipped another ECC 2.0 coordination slice on `main`:

- added `ecc coordinate-backlog` CLI command
- added dashboard global coordination action on `G`
- `G` now runs global dispatch first, then global rebalance, and reports one combined operator outcome
- updated footer/help so the operator surface distinguishes dispatch (`g`), rebalance (`B`), and full coordinate (`G`)
- added CLI parse coverage + dashboard clear-path coverage

Validation this pass:
- `cargo test` -> 77 passed
- live tmux smoke launch still stayed up (`tmux has-session` -> 0) after the new action landed
- launch log still has old unused-code warning noise, but the dashboard process survives startup

This is the first explicit one-step operator control for backlog coordination instead of making the operator chain multiple global actions manually.

## Comment 25 by user1 (2026-04-08)

Shipped another ECC 2.0 coordination-health slice on `main`:

- added manager-level `coordinate_backlog(...)` summary so CLI and TUI share the same orchestration result
- global coordinate now reports what remains after one pass instead of implying a sweep necessarily cleared everything
- corrected the semantics from "remaining lead backlog" to the more honest "remaining unread task-handoff sessions" because newly spawned delegates still have unread handoff work
- added manager integration coverage for the limited-pass case so the remaining-backlog math is asserted in code

Validation this pass:
- `cargo test` -> 78 passed
- live tmux smoke launch still stayed up (`tmux has-session` -> 0) after the summary refactor

Net effect: the operator surface is more truthful now. `G` no longer implies completion; it reports how much unread handoff pressure is still sitting in the system after the dispatch/rebalance pass.

## Comment 26 by user1 (2026-04-08)

Shipped `a3f600e` to `main`.

This slice makes `coordinate_backlog` classify the remaining unread task-handoff pressure after a pass instead of only reporting a raw remaining count.

What changed:
- `ecc coordinate-backlog` now reports remaining unread sessions/messages as `[absorbable, saturated]`
- dashboard `G` uses the same shared manager outcome and surfaces the same classification in the operator note
- manager now distinguishes between backlog the current team can still absorb and backlog that is effectively saturated against existing team capacity

Validation:
- `cargo test` -> `79 passed; 0 failed`
- tmux smoke launch still stays up (`tmux has-session` -> `0`)

This makes the remaining-backlog signal actionable: one coordination pass can now say whether the system still has room to absorb follow-up work or whether the operator is looking at real saturation.

## Comment 27 by user1 (2026-04-08)

Shipped `91e1453` to `main`.

This slice makes the assignment path saturation-safe instead of only reporting saturation after the fact.

What changed:
- when a lead team is at capacity and delegates already have inbox backlog, ECC now defers new handoffs instead of stacking more unread work onto those delegates
- `drain-inbox`, `auto-dispatch`, `coordinate-backlog`, and dashboard actions now distinguish `routed` vs `deferred`
- deferred handoffs stay unread in the source inbox so the operator/daemon can rebalance or retry later instead of deepening the backlog invisibly

Validation:
- `cargo test` -> `81 passed; 0 failed`
- tmux smoke launch still stays up (`tmux has-session` -> `0`)

This turns the saturation classification into behavior: saturated teams stop accepting more queued handoff load until capacity clears.

## Comment 28 by user1 (2026-04-08)

Shipped `19ad704` to `main`.

This slice makes the daemon react to deferred saturation pressure within the same heartbeat instead of waiting for the next cycle.

What changed:
- the daemon now runs backlog coordination as one cycle
- if the first auto-dispatch pass defers work because teams are saturated, and the same-cycle rebalance frees capacity, ECC immediately runs one recovery dispatch pass
- this keeps deferred handoffs from sitting around for a full heartbeat when the system just created room to absorb them

Validation:
- `cargo test` -> `83 passed; 0 failed`
- tmux smoke launch still stays up (`tmux has-session` -> `0`)

This is the first daemon-side step from passive reporting toward real auto-coordination.

## Comment 29 by user1 (2026-04-08)

Shipped `08e9d0e` to `main`.

This slice makes daemon recovery pressure visible to the operator instead of leaving it implicit.

What changed:
- daemon activity now records dispatch deferred-count pressure, not just routed-counts
- daemon activity now records recovery-dispatch passes separately from the initial dispatch pass
- dashboard metrics now show:
  - last daemon dispatch as `routed / deferred`
  - last daemon recovery dispatch as its own line
  - last daemon rebalance unchanged

Validation:
- `cargo test` -> `84 passed; 0 failed`
- tmux smoke launch still stays up (`tmux has-session` -> `0`)

This makes it easier to tell whether the daemon is actually clearing saturation or repeatedly hitting it.

## Comment 30 by user1 (2026-04-08)

Shipped `f498dc0` to `main`.

This slice adds the first chronic-saturation policy change to the daemon.

What changed:
- when the previous daemon cycle ended with deferred saturation pressure and no recovery dispatch, the next cycle now prefers `rebalance -> dispatch` instead of always `dispatch -> rebalance`
- the policy uses the persisted daemon activity we already track (`last_dispatch_deferred` + recovery timing)
- this means ECC stops re-hitting obviously saturated teams with the same ordering when the previous cycle already told us rebalance should come first

Validation:
- `cargo test` -> `86 passed; 0 failed`
- tmux smoke launch still stays up (`tmux has-session` -> `0`)

This is a real daemon policy change, not just more visibility: coordination order now adapts to chronic saturation history.

## Comment 31 by user1 (2026-04-08)

Shipped `a6f798e` to `main`.

This slice surfaces the daemon’s chronic-saturation policy state directly in the operator UI.

What changed:
- the rebalance-first policy now lives on `DaemonActivity` as shared state logic instead of being daemon-local only
- dashboard metrics now show the current coordination mode:
  - `dispatch-first`
  - `rebalance-first (chronic saturation)`
- this makes it visible when ECC has switched strategy because prior cycles kept deferring work without recovery

Validation:
- `cargo test` -> `87 passed; 0 failed`
- tmux smoke launch still stays up (`tmux has-session` -> `0`)

This keeps the operator surface aligned with the daemon’s actual policy instead of making you infer it indirectly from timestamps and counts.

## Comment 32 by user1 (2026-04-08)

Shipped d4cdeca to main.

This adds the next daemon-policy slice on top of chronic saturation handling:
- persistent cooloff detection in DaemonActivity
- if chronic saturation is active and a rebalance-first cycle reroutes 0 handoffs, ECC skips the immediate dispatch retry for that cycle instead of poking saturated teams again
- the dashboard now surfaces the stronger mode explicitly as rebalance-cooloff (chronic saturation)

Validation:
- cd ecc2 && cargo test -> 89 passed; 0 failed
- live tmux smoke launch still stayed up (tmux has-session -> 0)

This turns the chronic-saturation signal into a real daemon-side suppression rule rather than only telemetry.

## Comment 33 by user1 (2026-04-08)

Shipped d4cdeca to main.

This adds the next daemon-policy slice on top of chronic saturation handling:
- persistent cooloff detection in DaemonActivity
- if chronic saturation is active and a rebalance-first cycle reroutes 0 handoffs, ECC skips the immediate dispatch retry for that cycle instead of poking saturated teams again
- the dashboard now surfaces the stronger mode explicitly as rebalance-cooloff (chronic saturation)

Validation:
- cd ecc2 && cargo test -> 89 passed; 0 failed
- live tmux smoke launch still stayed up (tmux has-session -> 0)

This turns the chronic-saturation signal into a real daemon-side suppression rule rather than only telemetry.

## Comment 34 by user1 (2026-04-08)

Shipped 9952fcb to main.

This closes the next daemon-policy gap after chronic saturation cooloff:
- rebalance-first cycles that successfully route work now record that dispatch as recovery
- that means cooloff/chronic mode can actually clear once pressure starts moving again, instead of lingering just because the system had entered rebalance-first mode earlier

Validation:
- cd ecc2 && cargo test -> 90 passed; 0 failed
- live tmux smoke launch still stayed up (tmux has-session -> 0)

## Comment 35 by user1 (2026-04-08)

Shipped 09f6bc3 to main.

This makes daemon recovery visible as an operator event instead of something you have to infer from the raw counters:
- DaemonActivity now exposes when chronic saturation was actually cleared
- the dashboard shows `Chronic saturation cleared @ ...` once ECC has moved out of chronic mode because recovery really happened

Validation:
- cd ecc2 && cargo test -> 90 passed; 0 failed
- live tmux smoke launch still stayed up (tmux has-session -> 0)

## Comment 36 by user1 (2026-04-08)

Shipped 40ed9c7 to main.

This makes the post-recovery state explicit instead of collapsing it back into plain dispatch-first:
- DaemonActivity now detects when ECC has stabilized after a recovery pass
- the dashboard shows `dispatch-first (stabilized)` once a later healthy dispatch confirms the system is back on a normal footing
- it also shows `Recovery stabilized @ ...` as the follow-on event after `Chronic saturation cleared @ ...`

Validation:
- cd ecc2 && cargo test -> 91 passed; 0 failed
- live tmux smoke launch still stayed up (tmux has-session -> 0)

## Comment 37 by user1 (2026-04-08)

Shipped 051d47e to main.

This is the first policy change that actually uses stabilized mode instead of only displaying it:
- once ECC is already back in `dispatch-first (stabilized)` and a fresh dispatch cycle has no deferred handoffs, the daemon skips the follow-up rebalance pass for that cycle
- that relaxes unnecessary churn once the system is demonstrably healthy again

Validation:
- cd ecc2 && cargo test -> 92 passed; 0 failed
- live tmux smoke launch still stayed up (tmux has-session -> 0)

## Comment 38 by user1 (2026-04-08)

Shipped cf7d3ae to main.

This quiets stale operator telemetry once ECC is already back in stabilized mode:
- in `dispatch-first (stabilized)`, the dashboard no longer keeps repeating the old recovery/rebalance event lines
- the operator still sees the stabilized state and the current healthy dispatch summary, but the noisy stale pressure traces are suppressed

Validation:
- cd ecc2 && cargo test -> 92 passed; 0 failed
- live tmux smoke launch still stayed up (tmux has-session -> 0)

## Comment 39 by user1 (2026-04-08)

Shipped 4784661 to main.

This uses stabilized mode to calm the attention model, not just the daemon policy:
- once ECC is in `dispatch-first (stabilized)`, inbox-only pressure stops getting promoted into the dashboard attention queue
- the sessions header also stops advertising inbox pressure in that state, while still surfacing real failed/stopped/pending sessions
- the metrics pane now reports stabilized backlog as absorbed instead of treating it like fresh attention

Validation:
- cd ecc2 && cargo test -> 93 passed; 0 failed
- live tmux smoke launch still stayed up (tmux has-session -> 0)

## Comment 40 by user1 (2026-04-08)

Shipped 3199120 to main.

This fixes the next real policy mismatch between the operator surface and the routing layer:
- delegate assignment now keys off unread `task_handoff` backlog instead of raw unread inbox noise
- dashboard route preview uses the same handoff-backlog signal, so the preview and the manager agree
- informational/unrelated unread messages no longer make an idle delegate look saturated

Validation:
- cd ecc2 && cargo test -> 95 passed; 0 failed
- live tmux smoke launch still stayed up (tmux has-session -> 0)

## Comment 41 by user1 (2026-04-08)

Shipped `63c437b` to `main`: aligned the remaining dashboard backlog surfaces with the handoff-backlog routing model.

What changed:
- session table now shows `Backlog` instead of `Inbox`
- session summary / attention queue use unread `task_handoff` pressure instead of raw unread-message counts
- route preview, routing policy, table, and attention model now speak the same backlog language

Validation:
- `cd ecc2 && cargo test` -> `95 passed; 0 failed`
- tmux smoke launch -> `tmux has-session` returned `0` after starting `cargo run --quiet -- dashboard`

Kept the preserved local social/video scratch untouched.

## Comment 42 by user1 (2026-04-08)

Shipped `2fba71f` to `main`: aligned delegate/team surfaces with handoff-backlog semantics instead of generic inbox noise.

What changed:
- `get_team_status` now uses unread `task_handoff` backlog, not raw unread-message counts
- delegated team board output now says `Backlog` / `backlog N handoff(s)`
- selected delegate list in the TUI now shows backlog, not inbox
- route preview strings now say `with backlog ...`
- remaining backlog-pressure classification now keys off real handoff backlog the same way the dashboard and assignment policy do

Validation:
- `cd ecc2 && cargo test` -> `96 passed; 0 failed`
- tmux smoke launch -> `tmux has-session` returned `0` after starting `cargo run --quiet -- dashboard`

Kept the preserved local social/video scratch untouched.

## Comment 43 by user1 (2026-04-08)

Shipped `9d766af` to `main`: tightened ECC 2.0 operator language so the UI speaks in backlog terms instead of the old inbox phrasing.

What changed:
- help now says `delegate handoff backlog` instead of `delegate inboxes`
- drain help text now refers to unread handoffs from the selected lead
- selected-session metrics now say `Message inbox clear` for the recent-message pane, so it no longer collides semantically with backlog state

Validation:
- `cd ecc2 && cargo test` -> `96 passed; 0 failed`
- tmux smoke launch -> `tmux has-session` returned `0` after starting `cargo run --quiet -- dashboard`

Kept the preserved local social/video scratch untouched.

## Comment 44 by user1 (2026-04-08)

Shipped another ECC 2.0 orchestration slice to main: added a real \ command that mirrors the dashboard’s daemon/backlog policy state. It reports global handoff backlog, absorbable vs saturated sessions, auto-dispatch policy, coordination mode, chronic saturation streak, operator escalation, and latest daemon dispatch/recovery/rebalance passes. Verified with \ (102 passed), a live \ invocation, and a tmux dashboard smoke launch.

## Comment 45 by user1 (2026-04-08)

Shipped another ECC 2.0 orchestration slice to main: added a real `ecc coordination-status` command that mirrors the dashboard daemon/backlog policy state. It reports global handoff backlog, absorbable vs saturated sessions, auto-dispatch policy, coordination mode, chronic saturation streak, operator escalation, and the latest daemon dispatch/recovery/rebalance passes. Verified with `cargo test -q` (102 passed), a live `cargo run -q -- coordination-status` invocation, and a tmux dashboard smoke launch.

## Comment 46 by user1 (2026-04-08)

Shipped another ECC 2.0 orchestration slice to main: `ecc coordination-status` now also supports `--json` for automation. Verified with `cargo test -q` (104 passed), a live `cargo run -q -- coordination-status --json` invocation, and a tmux dashboard smoke launch.

## Comment 47 by user1 (2026-04-08)

Shipped another ECC 2.0 orchestration slice to main: `ecc coordination-status` now supports `--check` with exit codes for automation (`0` healthy, `1` absorbable backlog, `2` saturated/escalation-needed). Verified with `cargo test -q` (106 passed), a live `cargo run -q -- coordination-status --check` invocation, and a tmux dashboard smoke launch.

## Comment 48 by user1 (2026-04-08)

Shipped another ECC 2.0 orchestration slice to main: `ecc coordination-status --json` is now self-describing with derived `mode`, `health`, and `operator_escalation_required` fields, so automation no longer has to reverse-engineer daemon state from raw counters. Verified with `cargo test -q` (106 passed), a live `cargo run -q -- coordination-status --json` invocation, and a tmux dashboard smoke launch.

## Comment 49 by user1 (2026-04-08)

Shipped another ECC 2.0 orchestration slice to main: `coordinate-backlog` now supports `--until-healthy --max-passes N`, so backlog coordination can run as a bounded loop instead of a single manual pass. Verified with `cargo test -q` (108 passed), a live `cargo run -q -- coordinate-backlog --until-healthy --max-passes 2` invocation, and a tmux dashboard smoke launch.

## Comment 50 by user1 (2026-04-08)

Shipped another ECC 2.0 orchestration slice to main: `coordinate-backlog` now supports `--json`, including per-pass summaries plus final coordination status when used with `--until-healthy`. Verified with `cargo test -q` (110 passed), a live `cargo run -q -- coordinate-backlog --until-healthy --max-passes 2 --json` invocation, and a tmux dashboard smoke launch.

## Comment 51 by user1 (2026-04-08)

Shipped another ECC 2.0 orchestration slice to main: `coordinate-backlog` now supports `--check`, so the bounded coordination loop can return a final automation-safe exit code after running its passes. Verified with `cargo test -q` (111 passed), a live `cargo run -q -- coordinate-backlog --until-healthy --max-passes 2 --check` invocation, and a tmux dashboard smoke launch.

## Comment 52 by user1 (2026-04-08)

Shipped `afb9796` to `main`.

Added a higher-level automation bridge on top of the new coordination status/check/json surfaces:
- `ecc maintain-coordination`
- no-ops when coordination is already healthy
- otherwise runs bounded coordination until the system becomes healthy or reaches a stop condition
- supports `--json` and `--check`

Verification for this slice:
- `cargo test -q` -> `114 passed; 0 failed`
- `cargo run -q -- maintain-coordination --json --check` -> healthy no-op JSON, `exit=0`
- tmux smoke confirmed `ecc-tui dashboard` still launches and renders after the change

## Comment 53 by user1 (2026-04-10)

Closing this as shipped. ECC 2.0 now has the lead/delegate orchestration surface in product form: natural multi-agent spawn, delegated handoffs, assignment/rebalancing, daemon coordination, backlog routing, approval queueing, lead-centric team metrics, cross-session navigation, and automatic worktree merge/prune flows. This issue was the umbrella for that capability, and the current `main` implementation now satisfies the original requirements rather than leaving them as prototype-only work.

## Comment 54 by user1 (2026-04-10)

Closed as shipped on `main`.