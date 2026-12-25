---
title: Track project work with DevLog
lang: en
locale: en-US
language_name: English
translation_key: bmforge-component-dl
component_id: "bmforge.dl"
spec_version: "0.4.0"
spec_status: "draft"
---

Select `bmforge-dl` once per project. A maintainer can then ask for a
change, commit, merge or release in ordinary language. The agent runs
the installed DevLog client. The owner retains control of which changes
may be committed, merged, pushed or released.

## Start work

Check the checkout root, branch, GitHub `origin` and working changes.
Run `dl start` before every new or resumed task and wait for success.
All work counts, including discussion, read-only review, skill installation
and standalone requests to commit, merge or release. Start before installing
`bmforge-dl` itself when the owner selects it. The agent runs the client.
The skill manager leaves tracking to the agent. DevLog selects or resumes
the task.

## Decide what to time separately

Use judgment to group work by outcome. One conversation can contain
multiple issues. A question about the current fix belongs with that fix.
A separate investigation deserves its own entry. Discussion alone may
deliver the requested advice. Pause unfinished work with `dl pause` for a
real break and resume it with `dl start`.

DevLog allows one unfinished task per repository. Before taking up an
independent issue in the same project, finish the current entry and start
another. If an issue remains open, describe the progress and outstanding
work. Returning to it starts a new entry. Ending a timer grants no
authority to change GitHub issue state.

## Keep tests out of the daily report

Identify the project that owns the request before starting. Issue live
tracking commands from that project's checkout only. DevLog derives the
repository from Git's `origin`. A disposable checkout can have a plausible
GitHub remote even when it exists only for a test.

Keep the owning task running while testing. Scope the directory change
to a subshell, for example `(cd "$fixture" && scripts/test)`, or return to
the owning checkout before the next live command. A directory change
requires no timer operation or routine status check. For a genuine change
of assignment, start in the newly assigned opted-in project and start
again in the original checkout when resuming its work.

Never start, close, commit, merge or publish through live DevLog from
a fixture. When exercising DevLog itself, use a recording substitute or an explicitly isolated test
service and data store. If isolation is uncertain, stop the fixture check
and report the gap. Leave live history untouched.

## Describe the work

Start when the conversation turns to project work, even if the first
request is just to investigate. Keep the task ID returned by DevLog.
Measure elapsed work time across the conversation, the agent's analysis
and planning, implementation and testing. Keep one task open across
replies and changes of activity while the goal stays open. Summarize the
outcome once at the end.

At completion, name the subject and what changed, what you learned or
what blocked progress. Include an issue or version when it identifies
the work. Keep secrets out. For an approved commit or merge, put that
description in the Git subject. Respect any message the owner supplies.

Omit routine tracking comments such as “Also used DevLog” from task
descriptions and commit or merge subjects. Mention DevLog only when
it is relevant to the work or a blocker.

Every completed task requires a description in the daily report. For
work without a commit or merge, supply a nonblank description naming
the work and outcome. A status label or chat summary cannot satisfy this
requirement. The task retains its time and has no Git commit attached.

**Adoption prerequisite.** The DevLog client, service and report must
support descriptive closure. DevLog 2.1.0 lacks this capability. If
blocked, pause active time when work stops, report the pending task ID
and proposed description, and leave the task unfinished. Never substitute
an anonymous close or an empty Git commit.

## Perform the approved operation

Starting work grants no Git or release permissions. If the owner has
authorized only implementation, leave the work uncommitted. When an
operation is authorized, invoke its wrapper once with the intended arguments.

- **Finish without a Git operation.** Run `dl close "$description"` once when a task
  such as discussion, installation, verification or uncommitted editing
  finishes. It retains active time for the repository's running or paused
  task without changing files, index or refs. Never discard time with
  `dl cancel` or create an empty commit. Successful commits and merges
  already close their tasks. Start again before further work.
- **Commit and push.** Check staged, unstaged and untracked files and the
  push destination. `dl commit "$message"` stages all changes, commits,
  records completion and then pushes. Stop for unrelated changes, a
  partial commit or missing push approval. Preserve the working tree and
  index while resolving the scope with the owner.
- **Merge.** Confirm the current destination and the requested source.
  `dl merge "$branch" "$message"` creates a local `--no-ff` merge commit
  and completes the task without a push. A conflict or an already merged
  branch leaves the task open. Report the actual Git state.

## Publish from one request

An explicit `dl publish` request authorizes each required `dl commit` and
push within the agreed release scope, checkpoint recording after a pass
and publication. The agent performs these steps without asking again.
Respect explicit restrictions. Standalone operations, unrelated work and
deployment require separate approval.

1. Apply the commit checks above before each candidate commit. Skip
   committing on a clean tree. After each successful commit and push,
   run `dl start` before continuing with release verification.
2. Complete the full release review and checkpoint on the exact clean
   commit. If approved corrections change the candidate, repeat step 1
   and review the new commit. Record only the final verified pass.
3. Verify DevLog selects the intended `scripts/new-release.sh`. Run
   `dl publish "$version" "$codename"` once, appending a requested next
   branch only when specified. Keep interactive confirmation. The script
   owns its internal merges, release commit, tag and pushes.
4. Publication records new tags and leaves the timer running. Verify
   published refs and DevLog recording separately, then run `dl close "$description"`.

## Recovery

Stop on a missing client, failed start or failed operation. Never bypass
DevLog or repeat a mutation to repair its record. Inspect the checkout,
commit IDs, task result and relevant refs before reporting what succeeded.

- For an uncertain start or close, check `dl status` and reconcile the
  repository and task ID before taking further action. A failed close
  after publication is a tracking issue. Preserve the published release.
- If Git created a commit or merge but recording is uncertain, use
  `dl commit --record "$full_sha"` for that verified commit. This records
  it without another commit or push. Handle an outstanding push separately
  within the owner's authorization.
- If publication succeeded but tag recording failed, inspect
  `dl releases sync --dry-run`. Use `dl releases sync` within the approved
  scope of local tags. Never republish to recover tracking.

## Approved runtime modules

None. This optional development workflow uses the existing DevLog CLI,
Git and project release script. It requires no other BMForge skill,
application import, hook or change to release tooling. The pin records
the specification version. DevLog installation and configuration remain
outside skill setup.

## Acceptance checks

- Ask separately for a discussion, read-only review, skill installation
  and a resumed fix without mentioning the timer. Observe a successful
  `dl start` before each task, including the first installation of this
  skill. Withhold the client or fail the start and verify work stops.
- Install the skill alone and verify the offline instructions. Check that
  the manager issues no additional tracking commands and preserves existing
  files and refs. An unselected project keeps its ordinary workflow.
- Discuss a fix, ask a follow-up question, test it and then investigate
  another issue in the same conversation. Expect one task through the
  follow-up and tests, then a distinct task for the second issue.
- Exercise a temporary repository with a GitHub-shaped test origin under
  an owning project task. Verify the owner keeps the same task ID,
  the fixture contacts only the substitute or isolated service and no
  fixture project, task or release appears in live reporting.
- Follow the skill's worked example from discussion through an approved
  commit and a separate verification.
  Compare the report with the handoff. The commit subject explains the
  fix. The verification summary names the check and result under its own
  task ID. Verify which text the client actually recorded.
- Omit the description or supply empty or whitespace-only text. Require
  refusal with the task, intervals and Git state unchanged. Close running
  and paused tasks with distinct descriptions. Verify the daily report
  shows each description against the right ID with retained active time,
  unchanged Git state and no second close after commit or merge.
- Request publication alone with a clean candidate, with pending work
  and with a correction during review. Expect zero, one and two candidate
  commits and pushes respectively. Verify tracking restarts after each,
  only the final clean commit passes, and one close follows verification.
- With isolated tracking in disposable checkouts, authorize each operation separately. Verify
  one recorded commit and push, a two-parent merge with unchanged remote
  refs, and one confirmed release with the original arguments and tag.
  Check that a missing checkpoint blocks publication.
- Withhold push permission or include unrelated work. Verify that no
  staging, commit or push occurs. Interrupt recording after a commit or
  release and verify recovery preserves the original IDs.
