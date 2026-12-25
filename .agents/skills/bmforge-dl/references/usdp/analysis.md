# Analysis gives behaviour an owner

[Our Unified Process](../usdp.md)

The dispatcher changes a **collection**. The driver starts a **route**.
A project that models only the editor might never notice that those two
actions compete. Analysis makes the connection visible before the choice
of a framework or a database settles it by accident.

## Analysis class

An analysis class names a kind of participant by what it knows or does.
An object is a particular participant, such as this morning's route.
Three perspectives help us discover responsibilities.

- A **boundary** understands an exchange with an actor. The dispatch
  boundary receives a proposed time and explains a refusal. The driver
  boundary receives notice that a route has started.
- A **control** coordinates the work of a scenario. Rescheduling brings
  the proposal and the state of its route together to reach a decision.
- An **entity** represents something meaningful beyond the exchange.
  A Route knows whether it has begun. A Collection has an accepted time
  and belongs to a Route.

These are ways of thinking about responsibility. A single operation
may eventually handle the whole collaboration. A shared responsibility
may need several design participants. Counting classes tells us little
about whether the analysis is sound.

## Use-case realization

A use case describes what happens across the system boundary. A
realization explains how participants inside the system make that
behaviour possible. A scenario brings their collaboration to life.

For [UC-07](requirements.md#use-case), the dispatch boundary conveys a
proposal. Rescheduling considers the Collection together with its Route.
An open Route permits a change to the accepted time. A departed Route
rules it out. The boundary explains the result. The driver sees the
accepted time in either case.

Now add **Import tomorrow's changes**. Its boundary speaks to a file
provider. Does a late file have permission to change a departed route?
If the same rule applies, two realizations depend on the same knowledge.
A restriction attached solely to an editor would leave the second path
unexplained. An analysis package can gather these related responsibilities
under Scheduling when several goals depend on them.

## An idea at the right level

“Allow a supervisor to reopen the route” challenges the [invariant](requirements.md#conditions).
It raises a question for the architect about authority and the driver's
commitment. “Keep a revision number on the row” is a [design idea](design.md).
It might protect an agreed rule. It cannot tell us which rule people want.

An existing implementation gives useful clues. The fact that an importer
can overwrite a time tells us what happened. Whether that behaviour is a
privilege or a defect remains an inference until the project supplies
intent. This distinction lets us improve the analysis of a mature system
without treating every accidental behaviour as a requirement.
