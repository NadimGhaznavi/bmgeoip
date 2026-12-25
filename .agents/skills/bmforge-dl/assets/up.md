# UC-DL · Track project work through DevLog

[Project scenarios](../README.md) · [bmforge-dl](../../../.agents/skills/bmforge-dl/references/specification.md) `__SPEC_VERSION__` · [Pin](../../../.agents/bmforge/lock.json)

**Starter · unverified.** Identify the checkout, approved change and release owner.

## Use case

A maintainer requests verification or asks for `dl publish`. The agent
tracks the work and prepares the release without repeated approval.

## Analysis

The maintainer controls what may be published. DevLog tracks the task.
Git owns the history and the project owns the release procedure.

## Design

Run `dl start` before every new or resumed task. Wait for success.
Use one timer for the conversation, analysis, planning, implementation
and testing for one goal. Use judgment to finish one entry and start
another for an independent issue in the same conversation. Keep the task ID. DevLog identifies the project by its GitHub origin.
Run temporary checks in a subshell and return to the owning checkout
without switching timers. Start in another project only for a new
assignment there.
Use a substitute or isolated DevLog service and database for fixtures.
Verify that no fixture appears in the daily report.

Every completed task requires a description in the daily report.
Omit routine comments about using DevLog to track the task.
Use a descriptive commit or merge subject. For other work, supply the
outcome on close. If unsupported, pause when work stops and report the
pending task ID and intended description.

Finish verification alone with `dl close "$description"`. A publish request covers each
required candidate commit and push. Check every path and destination.
Skip clean trees and stop for unrelated changes. After each `dl commit`,
run `dl start` before reviewing the new clean commit. Record the passing
checkpoint, confirm publication, verify refs and tag recording, then
run `dl close "$description"`.
Use the [skill](../../../.agents/skills/bmforge-dl/SKILL.md) for the
approved operation. If recording fails after Git succeeds, preserve the
commit and identify it by its full ID.

## Artifacts

Link the project instructions, release script and verification procedure.
Record the client version and the observed task, commit or release tag.

## Acceptance

In a disposable project, verify tracking precedes discussion, read-only
review, skill installation and resumed edits. Fail the start and verify
the agent stops before work begins. Check a commit
and push, a local merge and a release separately. Include an unrelated
edit and verify it stays out of history. Interrupt recording and confirm
that recovery produces no duplicate commit or release. Compare clean and
dirty candidates. Compare the commit subject and a separate verification
summary with their task IDs in the daily report. Verify retained time and unchanged Git state on close.
