---
name: bmforge-dl
description: Use DevLog automatically for every new or resumed project task, including discussion, read-only review, skill installation, verification, commits, merges and releases. Close completed tasks and prepare required commits for dl publish.
---

# Track work with DevLog

Apply [our Unified Process](references/usdp.md).
DevLog uses the GitHub repository in the checkout’s `origin` to identify
the project whose time it tracks. Start in the checkout that owns the request.
Run `dl start` at the repository root before every new or resumed task.
Wait for success before proceeding. All work counts, including discussion,
read-only review, skill installation and standalone commit, merge or release
requests. Start as soon as the project conversation begins. Keep one
timer running through the conversation, analysis, planning, implementation
and testing. A reply or a change of activity does not end the task.
Let DevLog handle resumption. Tracking grants no permission to edit.

Use the installed client. If the shell lacks `dl` on `PATH`, use the
native executable at `/opt/prod/devlog/bin/dl` when installed.

Handle the commands yourself. Follow the project's approvals and use the
matching command **once** for each authorized operation.

| Operation | Command | Effect |
| --- | --- | --- |
| `git commit` and push | `dl commit "$message"` | Stages all changes, commits, closes the task and pushes. Check every path and confirm push authority first. |
| `git merge` | `dl merge "$branch" "$message"` | Creates a local merge commit on the current branch and closes the task without pushing. |
| Publish with `scripts/new-release.sh` | `dl publish "$version" "$codename"` | Runs the existing script and records new release tags. Append `"$next_branch"` only when specified. The timer is unchanged. |

## Decide when a task ends

Use judgment. Ask what the maintainer would want timed separately.
One conversation can cover several issues. Keep questions, experiments
and follow-up decisions serving the same outcome together. A discussion
can itself be a finished task when the requested result was advice.

- When moving to an independent issue in the same repository, finish
  the current task and run `dl start` for the next. DevLog allows one
  unfinished task per repository. If setting an issue aside, summarize
  progress and what remains. Start a fresh task when returning to it.
- For a genuine break in unfinished work, use `dl pause` and resume with
  `dl start`. Keep tracking during active discussion and analysis.
- Closing a time entry does not resolve a GitHub issue.

## Keep the timer on the owning project

Run live DevLog commands only from the owning project. Keep its timer
running during temporary work. For example, from the owning checkout run
`(cd "$fixture" && scripts/test)`. The shell returns to the owning
checkout for the next command. If you changed directories directly,
return there before the next live DevLog operation. No routine
`dl status` check or timer restart is needed for a directory change.

When the owner actually assigns work in another opted-in project, run
`dl start` in that checkout. On resuming the original work, run `dl start`
back in its checkout. Let DevLog handle the switch.

Never send fixture activity to live DevLog, even if the fixture has a
GitHub `origin`. To test tracking, use a recording substitute or an isolated test service
and database. If isolation is uncertain, stop that check and report it.

## Describe the work

Keep the task ID from `dl start`. Track the same goal across conversation
turns until the work finishes. Write a short description naming the subject
and the change, finding or blocker. Use it as the commit or merge subject
unless the owner specified the message. Keep secrets out.

Omit routine tracking comments such as “Also used DevLog” from task
descriptions and commit or merge subjects. Mention DevLog only when
it is relevant to the work or a blocker.

Every completed task requires a description in DevLog. For work without
a commit or merge, use `dl close "$description"`. Name the work and its
outcome. Never submit a blank description or a status such as “Completed”.

This requires a client and service that support descriptive closure.
DevLog 2.1.0 cannot do this. If blocked, pause active time with `dl pause`
when work stops. Report the task ID and intended description. Leave
completion pending. Never create a commit or close anonymously to work
around missing support.

## Example

1. The maintainer asks why a non-root container cannot import its package.
   Run `dl start` before investigating. DevLog returns task 41.
2. The maintainer asks for a fix. Continue on task 41 while reproducing
   the problem in a temporary repository and fixing the publisher.
   After testing and explicit commit and push approval, review all paths
   and the destination, then run
   `dl commit "Let non-root containers read files from the release checkout (#44)"`.
   This finishes task 41.
3. For a subsequent verification request, run `dl start` again. Test the
   image and run
   `dl close "Verified UID 65532 could import the package and read the asset offline (#44)"`.
   The daily report must show this result on the verification task.

If the conversation moves on to a separate installation issue, start
another task for that issue even though the chat and repository are
unchanged.

## Finish work

When work finishes without a commit or merge, run `dl close "$description"` once. It keeps
the running or paused task's time and leaves Git untouched. This includes
discussion, verification and completed edits left uncommitted. Never use
`dl cancel` or create a commit to stop tracking. A successful commit or
merge already closes its task. Run `dl start` before continuing work.

## Publish a release

An explicit `dl publish` request authorizes the required candidate commits
and pushes within the agreed release scope. Do not ask again for each one.
This supplies the separate commit authorization for in-scope checkpoint
cleanup and permits recording the verified pass. A review alone grants neither.
Standalone commits, unrelated changes and deployment need separate approval.

1. Review staged, unstaged and untracked paths and the push destination.
   Stop for unrelated changes or a prohibited push. Skip the commit on a
   clean tree. Otherwise run `dl commit "$message"` for the reviewed work.
2. After each successful commit, run `dl start` before verification.
   Run the full checkpoint on the exact clean commit. If review requires
   in-scope changes, repeat the path review, commit, start and checkpoint.
   Record a pass only for the final verified commit.
3. Run `dl publish` once with the approved arguments. Keep interactive
   confirmation and leave the script's internal Git commands alone.
4. Verify published refs and DevLog tag recording, then run `dl close "$description"`.
   If any step fails, stop and inspect the result before proceeding.

## Recovery

If the requested scope differs from the command's effects, stop before
running it. If `dl` is unavailable or fails, report the blocker and any
completed steps. Never fall back to a bare command or blindly retry.
Use the [recovery procedure](references/specification.md#recovery) and
include the verified result in the [handoff](references/usdp/evolution.md#handoff).
