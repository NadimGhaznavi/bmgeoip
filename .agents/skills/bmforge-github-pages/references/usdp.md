# Our Unified Process

A dispatcher opens a collection booked for 09:00. The driver leaves.
The dispatcher tries to move it to 10:00. **Which time should the driver see?**

That is the kind of question a human architect and an AI agent work out
together. The architect knows what people need and decides which tradeoffs
are acceptable. As the agent, bring the project's evidence, alternatives
and consequences into the conversation. Either of you can spot the
question that changes the design.

## Use the process

We use the Unified Software Development Process (USDP) throughout project
work. A use case gives the work a purpose. Architecture explains which
decisions reach beyond it. Each iteration gives us a chance to test an
important assumption and change our understanding.

![Work shifts across four phases. Iteration 3 draws on requirements, analysis, design, implementation and test together.](usdp/workflows.svg)

Read **across** to see how the emphasis of each workflow changes over
time. Read **down** through iteration 3. While designing a test we
discover that “leaves” could mean driving away or recording departure.
That question takes us back to requirements. The answer shapes the design
we try in a working increment. The bands illustrate one possible project.
[What changes over time?](usdp/evolution.md)

## A shared vocabulary

Before naming a use case, [check the system boundary](usdp/requirements.md#which-interactions-belong).
If a dispatcher works directly with another service and our application
plays no part, leave that interaction out of our use-case model.

Suppose the architect decides that recording departure closes editing.
In this fictional project the decision is **D-04**. The dispatcher's goal
is **UC-07 · Reschedule a collection**. Now a conversation can start at
either end of the software.

> **Architect** — Can we let dispatchers use the existing importer?
>
> **Agent** — UC-07 protects a departed route. The editor asks Scheduling
> to decide, but the importer writes directly. Should D-04 apply to both?
>
> **Architect** — Yes. The driver must be able to trust the schedule.
>
> **Agent** — Then the importer can share Scheduling's decision. The
> interesting case is a file prepared before departure and read after it.
> Both readers should still see 09:00.

Here is the proposed design and the observation that would test it.

![D-04 links the dispatcher's goal, the route, the scheduling decision, the service build, its callers and the expected 09:00.](usdp/traces.svg)

Each **model** explains the same system from a different perspective.
A **trace** connects related ideas across those perspectives. Here a
write in the importer leads back to a promise to the driver. The same
promise suggests a test we would miss if we exercised only the editor.

The two pictures describe the same work. A **workflow** is what we do.
A model holds what we understand. During design we might change both
an interaction and the deployment model. During testing we might find
a missing alternative in the use case. The project grows as a whole.

In a real project use its own names, decisions and links. An explanation
in a scenario, a sketch, a source file and a test are all **artifacts**
we can point to together. Preserve the reasoning that would be lost with
the conversation. The code already tells us how it runs.

## Who owns the behaviour?

Suppose a reader follows a language link and lands on the wrong page.
Does the site supply the wrong translation URL? Correct that local input
within scope. Does BMTheme generate a bad link from a valid URL? The
shared layout belongs to BMTheme. The same question applies if the layout
lacks a capability the reader needs, even when nothing has failed.

For a defect or gap in any upstream project we own, or unclear ownership,
stop before a local workaround. Tell the architect which goal is blocked,
who likely owns it and what evidence distinguishes the two paths. Wait
for authorization before filing a GitHub issue or changing upstream.
After the upstream fix and approved adoption, repeat the reader's check.

## Glossary

Each link opens a short, independent explanation inside this skill.

- [Use cases and actors](usdp/requirements.md) · [Scenarios](usdp/requirements.md#scenario) · [Constraints](usdp/requirements.md#supplementary-requirement)
- [Analysis classes](usdp/analysis.md) · [Use-case realization](usdp/analysis.md#use-case-realization)
- [Design and interfaces](usdp/design.md) · [Design alternatives](usdp/design.md#design-alternatives)
- [Implementation and builds](usdp/implementation.md) · [Deployment](usdp/deployment.md)
- [Test cases and evidence](usdp/testing.md) · [Traceability](usdp/testing.md#traceability)
- [Architecture and risk](usdp/evolution.md) · [Phases and iterations](usdp/evolution.md#phase) · [Working together](usdp/evolution.md#handoff)
