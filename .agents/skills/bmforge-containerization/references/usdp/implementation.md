# From a design to a build

[Our Unified Process](../usdp.md)

A schedule service promises to order changes and departures. A source
search reveals two writes to collection times. Does the running system
actually keep that promise?

## Component

The design describes a responsibility and an interface. The implementation
model identifies the concrete parts that provide them, how those parts
depend on each other and how they become a working system. A module,
database definition, executable or script may matter to that account.

For the [dispatch example](../usdp.md#a-shared-vocabulary), a schedule
operation in a service and a conditional write in its storage adapter
can realize one design decision. An importer with its own write introduces
a second route to the same state. That dependency matters even if the
importer lives in another repository.

A project link to the actual operation gives a maintainer a way into
the code. The explanation worth preserving is why both callers rely on
the same decision. The detailed query belongs with the implementation.
An engineering standard can constrain the choice of adapter. Its example
alone tells us little about the adapter this application actually calls.

## Build

A build brings a particular selection of components together. Integration
exposes assumptions that are invisible inside one component. A new
schedule service may distinguish a refusal from a timeout while an old
importer treats both as permission to try again.

An integration build plan describes which pieces need to work together
for the next meaningful demonstration. A single importer, the real
Scheduling operation and a test route can be enough to learn whether a
late change survives. A dependency outside that experiment remains an
open question.

An executable installed on a host and a service packaged in an image
can implement the same promise. [Deployment](deployment.md) explains
which one is actually reached. [Testing](testing.md) connects that
observation to what the driver should see.
