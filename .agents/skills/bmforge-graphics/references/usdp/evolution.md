# What changes over time

[Our Unified Process](../usdp.md)

[The shaded iteration](../usdp.md#use-the-process) raises a question
about a design that seemed adequate. Can we keep a departed route
fixed when two clients act at once? We know enough to try it. How much
of the application do we need to build to learn the answer?

## Architecture

Some decisions shape many use cases. A single authority for schedule
changes affects the editor, imports, driver updates and recovery after
a lost reply. This makes the stale edit an **architecturally significant**
scenario even if it rarely occurs. A response deadline or a constraint
on where data can live may shape that architecture just as strongly.

An architecture description selects the consequential parts of the
models and the reasons they belong together. An **architectural baseline**
is a foundation we can build on with some confidence. Here an executable
slice that lets departure compete with a change, under realistic conditions,
gives us reason to trust the choice. A sketch leaves that risk open.

## Risk

A risk combines uncertainty and consequence. A driver could rely on a
time the dispatcher has silently changed. The uncertainty is whether
every path respects departure. Building another editing screen teaches
us little. Driving two existing clients against the same schedule could
change the direction of the project.

## Phase

A phase expresses the question a project is trying to settle. A milestone
is the judgement that the evidence warrants moving forward.

- **Inception** concerns purpose and scope. Who benefits, where does the
  system end and is the idea worth pursuing?
- **Elaboration** concerns feasibility. Can we demonstrate the important
  architectural decisions and make a credible plan for the remaining work?
- **Construction** grows that foundation into an integrated product.
  Can intended users begin to use it under realistic conditions?
- **Transition** brings the product into use. Can people adopt, operate
  and rely on this release in their environment? Feedback can expose a
  gap in the software, in our account of it or in both.

An established application can enter another development cycle with a
great deal already known. A small correction can draw on that knowledge.

## Iteration

An iteration is a bounded opportunity to learn and deliver. An increment
is the capability gained. The model of the whole system evolves with
each increment. A team might demonstrate the departure rule through the
editor in one iteration and discover the importer in the next.

A **workflow** groups related activities by purpose. Designing an
experiment is test work even during elaboration. Deciding where a
process can run is design work that shapes the deployment model.
Several workflows may change one artifact in the same afternoon.

## Handoff

A worker is a responsibility someone takes on. An agent proposing a
design and the same agent evaluating it have different obligations.
The architect can sketch a design and the agent can discover an
unanswered question about intent. The project decides who has authority.

Imagine arriving tomorrow to find this beside UC-07. “D-04 applies
to imports. The editor refused the late save on build 18. The import
still writes directly. We have no observation of a late file.” That is
enough to resume the reasoning without recovering the original chat.
