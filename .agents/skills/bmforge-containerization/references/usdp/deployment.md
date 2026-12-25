# Where the software lives

[Our Unified Process](../usdp.md)

A dispatcher and an importer both use Scheduling. In a drawing that
looks like one owner. In operation the two clients may reach processes
that disagree about whether the driver has left.

A **node** is a place with computing resources. Connections between nodes
make some exchanges possible and introduce constraints on others. A
deployment model relates the parts of a [build](implementation.md#build)
to the places they run and the connections they rely on. The arrangement
can influence the design long before anyone performs an installation.

## One rule in three arrangements

Imagine the same service and schedule store in three applications.

| Arrangement | Where the decision happens | What could invalidate it? |
| --- | --- | --- |
| Bare metal | One service on a host uses a local store. | A scheduled import can write behind the service's back. |
| Containers | Several service instances use a shared store. | A lock private to one instance leaves another free to write. |
| Mixed | A native importer calls a containerized service backed by an existing database host. | An old client may still use the former database connection directly. |

The [analysis](analysis.md) still says that departure closes editing.
A deployment choice challenges the design when it changes who can
enforce that promise. Moving a process need not change the actor's goal.

## Deployment

An image is a build artifact. Publishing makes it available. Provisioning
prepares resources. A rollout determines which workloads serve requests.
A running process can still be the old version. These distinctions also
matter on a host where an installed executable can differ from the one
already in memory.

The operator's goal might be to replace the service without losing
accepted changes. A test on a clean installation cannot answer that
question. The relevant [evidence](testing.md#evidence) ties the running
version and configuration to an observation of the same schedule across
the change. If a target is unavailable, the actual failure and what
remains unknown are useful facts. A successful build cannot fill that gap.

The deployment model describes an arrangement. [Transition](evolution.md#phase)
concerns people's ability to adopt and operate a release in that arrangement.
