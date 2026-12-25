# Design makes the collaboration concrete

[Our Unified Process](../usdp.md)

A dispatcher reads an open route. A driver records departure. The
dispatcher submits a new time. The [analysis](analysis.md) tells us why
these actions belong together. The design has to explain what orders
them when the two people act through different clients.

## Use-case realization

In one design, the editor sends a proposed time to Scheduling. Scheduling
owns the accepted schedule. It decides whether the route is open and
applies the change as one indivisible decision relative to departure.
An import uses that same decision. The editor can disable a button for
convenience, but it cannot know what happened since it read the route.

In a different design a single owner processes both requests in order.
A shared transaction and an ordered stream have different failure modes.
What matters to the architect here is the point at which one action wins
and what each participant can then rely on. The example leaves the
mechanism open until that distinction matters.

## Interface

An interface describes what another participant can depend on, including
the meaning of a reply. “Refused” means the proposal had no effect.
Silence after submission leaves the outcome unknown to the caller. A
blind replay could repeat work that already succeeded.

A **subsystem** hides related decisions behind such interfaces. A
**design class** assigns state and operations to a particular participant.
A use-case realization in design shows how their interactions carry out
the [analysis realization](analysis.md#use-case-realization). In our
applications an activity can coordinate the goal while an interface
class owns external access and an entity carries values. These code
conventions leave room for several ways to realize one analysis class.

## Design alternatives

The architect asks whether a timeline would help the dispatcher. A
compact list makes the next collection easy to locate by name. A
timeline makes overlapping work visible but can bury a short collection
among several long ones. A sketch of the same busy morning in each view
lets the dispatcher judge the difference.

Both are designs for the dispatch boundary. Which serves the use case
depends on the decision the dispatcher needs to make. Either must still
explain a refused edit. Exploring the alternatives can reveal a new
goal, such as resolving conflicts, for the architect to consider.

## What a picture says

A class diagram shows enduring relationships such as one route and its
collections. A state machine shows which events are legal while a route
is open or departed. An activity diagram shows alternatives and work
that can happen independently. A sequence diagram makes the order of a
particular exchange visible. A communication diagram emphasizes who
must know whom. Each picture selects part of a model.

Here the driver receives confirmation of departure **before** the save.
Scheduling refuses 10:00, explains the refusal through the editor and
still returns 09:00 to the driver. Reversing the order can change the
right answer.

<details>
<summary>Departure while the editor is open · BMUml sequence</summary>

```json bmuml
{
  "type": "sequence",
  "title": "Departure while the editor is open",
  "lifelines": [
    {"id": "dispatcher", "name": "Dispatcher"},
    {"id": "editor", "name": "Editor"},
    {"id": "schedule", "name": "Schedule"},
    {"id": "driver", "name": "Driver"}
  ],
  "messages": [
    {"id": "m1", "from": "dispatcher", "to": "editor", "label": "Open collection"},
    {"id": "m2", "from": "editor", "to": "schedule", "label": "Read collection"},
    {"id": "m3", "from": "schedule", "to": "editor", "label": "09:00, route open", "kind": "reply"},
    {"id": "m4", "from": "driver", "to": "schedule", "label": "Record departure"},
    {"id": "m5", "from": "schedule", "to": "driver", "label": "Departure confirmed", "kind": "reply"},
    {"id": "m6", "from": "dispatcher", "to": "editor", "label": "Save 10:00"},
    {"id": "m7", "from": "editor", "to": "schedule", "label": "Request 10:00"},
    {"id": "m8", "from": "schedule", "to": "editor", "label": "Route started, retain 09:00", "kind": "reply"},
    {"id": "m9", "from": "editor", "to": "dispatcher", "label": "Explain refusal and show 09:00", "kind": "reply"},
    {"id": "m10", "from": "driver", "to": "schedule", "label": "Reload collection"},
    {"id": "m11", "from": "schedule", "to": "driver", "label": "09:00", "kind": "reply"}
  ]
}
```

</details>

The editable BMUml source accompanies the prose. Python applications
use `bmuml==1.2.0` with its packaged stylesheet and scripts. Reading
the example requires no viewer.

[Architecture](evolution.md#architecture) explains why some decisions
affect many goals. [Implementation](implementation.md) connects those
decisions to the parts that actually run.
