# What would convince us?

[Our Unified Process](../usdp.md)

The dispatcher sees “Change refused.” The driver sees 10:00.
Both observations could be accurate. The message alone never told us
what happened to the schedule.

## Test case

For [View route history](requirements.md#which-interactions-belong), give
the dispatcher a route with a recorded move from 09:00 to 10:00. Request
its history and check that both times appear in the right order. Make
the same history unavailable and repeat the request. The dispatcher must
see that history could not be retrieved. “No changes” would falsely
claim that the application had checked.

A case expresses a claim we can challenge. In [UC-07](requirements.md#scenario)
the dispatcher opens 09:00, the driver records departure and the dispatcher
requests 10:00. D-04 predicts a refusal and 09:00 for both readers.
The reverse order matters too. An application that refuses every change
could pass the first case while being useless.

## Test procedure

A procedure describes how to make that situation happen and observe it.
Two independent sessions can establish event order and reload the
accepted time. A test component can automate that experiment. A test
plan selects the cases, builds and environments that bear on the risk
in this iteration. These serve different purposes. The case can survive
a complete rewrite of the test harness.

## Evidence

A unit test may establish that a rule recognizes a departed route.
An integration test can expose a client bypassing the owner. A system
test can show what the two people actually see. A test on a different
target can expose a [placement assumption](deployment.md).
Each result has a scope, a revision and an environment. A blocked
observation leaves the claim open.

## Traceability

The late edit connects two lines of reasoning. The requirement predicts
an outcome. The implementation and deployment identify the system on
which to observe it. Bringing them together is how a test can challenge
a design instead of repeating its assumptions.

<details>
<summary>Check the observed time against D-04 · BMUml activity</summary>

```json bmuml
{
  "type": "activity",
  "title": "Check the observed time against D-04",
  "nodes": [
    {"id": "start", "type": "initial"},
    {"id": "decision", "type": "action", "name": "Read decision D-04"},
    {"id": "scenario", "type": "action", "name": "Trace departure before save"},
    {"id": "split", "type": "fork"},
    {"id": "write", "type": "action", "name": "Locate the conditional write"},
    {"id": "build", "type": "action", "name": "Identify the build"},
    {"id": "test", "type": "action", "name": "Derive the refusal case"},
    {"id": "combine", "type": "join"},
    {"id": "observe", "type": "action", "name": "Read both times after refusal"},
    {"id": "compare", "type": "action", "name": "Compare with D-04"},
    {"id": "end", "type": "final"}
  ],
  "flows": [
    {"id": "f1", "source": "start", "target": "decision"},
    {"id": "f2", "source": "decision", "target": "scenario"},
    {"id": "f3", "source": "scenario", "target": "split"},
    {"id": "f4", "source": "split", "target": "write"},
    {"id": "f5", "source": "write", "target": "build"},
    {"id": "f6", "source": "build", "target": "combine"},
    {"id": "f7", "source": "split", "target": "test"},
    {"id": "f8", "source": "test", "target": "combine"},
    {"id": "f9", "source": "combine", "target": "observe"},
    {"id": "f10", "source": "observe", "target": "compare"},
    {"id": "f11", "source": "compare", "target": "end"}
  ]
}
```

</details>

## Discrepancy

A disagreement gives us a place to start. The driver's screen might
be stale. The importer might bypass the rule. The running build might
predate the change. Even the test could expect the wrong time. An
independent read of the accepted schedule distinguishes several of
those explanations.

Once the cause is understood, the original scenario gives the correction
a fair test. Other callers of the same decision suggest regression cases.
A test evaluation explains how far the evidence reaches and what risk
remains for the architect to consider.
