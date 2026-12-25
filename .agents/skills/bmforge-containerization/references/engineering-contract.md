---
title: Engineering Contract
lang: en
locale: en-US
language_name: English
translation_key: bmforge-engineering-contract
---

**The smallest clear implementation that satisfies the contract wins.** BMForge is for the applications actually being built, not an imagined enterprise platform.

## Implementation authorization gate

**Discussion is not authorization to implement.** Read-only investigation,
requirements conversations, design alternatives and proposed specifications
may proceed without implementation approval. Do not change project files,
install dependencies, run migrations or perform other mutating implementation
steps until the user clearly authorizes the agreed scope. A direct instruction
to implement, fix or apply a change counts; no magic phrase is required. If
a conversational response leaves the intent to proceed unclear, ask.

Once authorized, implement and test within that scope without seeking
permission for each file. Pause for material scope expansions, new dependencies
or unapproved architectural choices. Implementation approval is separate from
permission to commit, push, release or deploy.

## Check upstream ownership

Before designing a fix or filling a missing capability, ask which project
owns the behaviour. Compare the affected scenario and the consumer's inputs
with the contract for the version in use. If the consumer violates a clear
rule, correct it locally within the approved scope.

If the evidence points to a defect or gap in BMForge, BMTheme or another
project we own, **stop the affected task before any local workaround**.
If ownership is uncertain, stop and bring the uncertainty to the architect.
Report the affected goal, likely owner, version if known, expected and
observed behaviour, and the smallest safe example or check. Explain the
impact and what remains uncertain. Keep private data out.

Wait for explicit authorization to open a GitHub issue in the owning
repository and to work on the fix there. Issue creation alone does not
authorize a fix or unblock the consumer. Once the upstream correction is
available and the owner approves adoption, resume in the consumer, apply
the approved change and rerun the original scenario. Report the version
actually tested and the result.

## Enterprise IT services

When an application needs infrastructure, including HTTPS without a database,
use the project's approved skill from [BMOps](https://github.com/NadimGhaznavi/bmops).
BMOps operates the infrastructure and owns the service catalogue and procedures.
If the skill or service is missing or its ownership is unclear, stop and
[report the gap](#check-upstream-ownership). Verify the outcome in the application.

## Required behaviour

1. **Implement only requested capability.** Reuse the chosen patterns and the project's existing conventions. Do not add generic frameworks, brokers, caches, background supervisors, feature switches, or other infrastructure without a concrete requirement.
2. **Validate at trust boundaries.** Check untrusted network input, configuration, credentials and external protocol messages at entry. Reject invalid external requests predictably. Do not duplicate those checks throughout trusted internal code.
3. **Trust internal contracts.** Once an invariant or validated contract is established, rely on it. An impossible internal state is a defect, not an invitation to manufacture a fallback.
4. **Fail fast and visibly.** Missing required resources, invalid startup configuration, failed binds, and broken internal invariants should produce an actionable error and stop the affected operation or service. Never fabricate success.
5. **Handle real distributed failures.** For required remote operations, use the necessary timeout, acknowledgement, and error reporting. Recovery and retries must be explicit, bounded, and justified by the operation's semantics, not added reflexively.
6. **Catch exceptions only to act.** Handle a known external error, release owned resources, add useful context, or perform specified recovery. Otherwise let it propagate. Do not blanket-catch exceptions, silently swallow errors, or return fake defaults.
7. **Test contracts, not speculation.** Verify normal behaviour, named acceptance checks, meaningful trust-boundary failures, and required startup/shutdown conditions. Keep tests proportional to the component.
8. **Classify by responsibility.** Follow [Activity / Interface / Entity]({{ site.baseurl }}{% link pages/classification.md %}): interface classes bridge technology or domain data access, activity classes orchestrate application operations, and entities hold values. Do not blend SQL, workflow and entity state into one class.
9. **Preserve approved runtime choices.** Component module inventories are binding. [Display visualization choices]({{ site.baseurl }}{% link pages/component-visualization.md %}) are likewise fixed by actual chart, map or graph requirements, not by Codex preferences. Do not replace or add infrastructure libraries, drivers or frameworks to solve a task without user approval and an updated component specification. Configure the known pattern rather than re-architecting it.

10. **Maintain the changelog for every completed change.** Update `CHANGELOG.md` under `## [Unreleased]` in the same task for code, tests, documentation, configuration, and maintenance, however small. Make `### Summary` the default for any meaningful feature, fix, or operational improvement, even when it stands alone; keep one summary per section. Follow [Changelog Maintenance]({{ site.baseurl }}{% link pages/changelog-maintenance.md %}).

## What failure should look like

| Situation | Contract-driven response |
| --- | --- |
| Public HTTP client sends malformed JSON | Return a clear 4xx response; keep serving valid requests. |
| Required HTTP port is already occupied | Report the bind error and abort startup. |
| Internal code violates an established invariant | Raise a meaningful error; don't continue with guessed values. |
| Required ZeroMQ exchange times out | Report failure to the caller; retry only if the application contract explicitly permits it. |
| Database transaction fails | Roll back that transaction and propagate the error; never report a successful commit. |

A health check reports actual application state; it is not a mandate to build a self-healing system. Follow [Application Health Checks]({{ site.baseurl }}{% link pages/health-checks.md %}): one existing interface, no monitoring background workers, and no direct CMDB-to-MariaDB probe. Security at exposed boundaries is mandatory where applicable, but redundant internal validation is not security.

Complete the lifecycle for each supported distribution before release.
Use [Installation]({{ site.baseurl }}{% link pages/component-installation.md %})
for native install, upgrade and uninstall. Record the last successfully
installed version and ownership under the native application's `BASE_DIR`.
Use [Containerization]({{ site.baseurl }}{% link pages/component-containerization.md %})
for the project publisher. Request image publication through BMOps.
Preserve databases, grants and volumes on removal.
The orchestrator owns workload rollout. Both distributions use the
[credentials contract]({{ site.baseurl }}{% link pages/component-credentials.md %}).
Ordinary removal retains credentials. Confirmed decommission revokes
only owned non-database credentials last. Test the actual lifecycle before claiming readiness.

## Review one scenario at a time

Use our Unified Process from the first conversation. Each skill carries
the orientation in `references/usdp.md` and linked topics in `references/usdp/`.
Trace the decision under discussion through the project's own artifacts.
Use the local
`bmforge-up-docs` skill for the project review when selected.
Keep the affected use case, analysis, design, project links
and test evidence current in the same authorized iteration. Show the architect
where observed behaviour differs from the agreed outcome. Treat inferred
requirements as proposals until the architect confirms them.

## Scope gate for Codex

For applications with more than one service, create an executable `scripts/services` supporting `start` and `stop`. Run the application's start/stop commands sequentially in an explicit order. Keep it simple; no dependency awareness is required.

Before adding nontrivial defensive logic or an additional layer, identify **the requirement or observed failure it solves**. If none exists, omit it. Prefer an understandable, observable failure over code that quietly limps forward.

The [component blueprints]({{ site.baseurl }}{% link pages/component-blueprints.md %}) define specific behaviours; [CMDB compliance]({{ site.baseurl }}{% link pages/cmdb-compliance.md %}) and the other existing processes govern deployment. A component skill must follow this contract, not replace it.

---

[Back to BMForge]({{ site.baseurl }}{% link index.md %})
