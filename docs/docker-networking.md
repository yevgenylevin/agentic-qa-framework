# Docker Networking and Orchestration

## Bridge Networking, DNS and Port Publishing

Verified: 2026-12-18.

Environment:

- Windows 11 with Docker Engine 28.5.2.
- Existing Linux AMD64 QA runner image.
- Python standard-library HTTP service.
- Disposable user-defined bridge networks.

Verified behavior:

- Containers sharing a user-defined bridge resolve
  each other by container name.
- Container-to-container HTTP communication does not
  require published host ports.
- Containers on separate bridge networks cannot resolve
  the experimental service name.
- Direct TCP connectivity between the tested networks
  was blocked.
- Docker allocated a dynamic host port successfully.
- The published port was bound to 127.0.0.1.
- Host-to-container HTTP communication returned HTTP 200.

A user-defined bridge is not necessarily an air-gapped
network. External connectivity depends on its configuration.

Container IP addresses and dynamically allocated host
ports must not be treated as permanent configuration.

All experimental containers and networks were removed.
The original Docker network inventory was restored.

Containerized GAD execution remains unqualified.

References:

- https://docs.docker.com/engine/network/drivers/bridge/
- https://docs.docker.com/engine/network/port-publishing/

## Host and Container Loopback Boundaries

Verified: 2026-12-18.

A loopback-only HTTP service was created in a dedicated
bridge network with a dynamically published host port.

Observed results:

- Service-container loopback request: HTTP 200.
- Peer-container DNS resolution: successful.
- Peer-container loopback connection: refused.
- Peer-container connection to service IP: refused.
- Windows host request through published port:
  RemoteDisconnected.

The service was recreated on the same network with the
same container name and published host port.

Changing the application binding to 0.0.0.0 produced:

- Peer-container HTTP response: 200.
- Windows host HTTP response: 200.

Container loopback and host loopback are distinct
network namespace boundaries. Port publishing does not
override the application listening address.

Binding to all container IPv4 interfaces does not
automatically publish the service on all host interfaces.

The host binding remained restricted to 127.0.0.1.

Containerized GAD execution remains unqualified.

## Compose Orchestration and Health Checks

Verified: 2026-12-18.

Existing GAD Compose configuration reviewed without
starting or modifying its development container.

A disposable two-service Compose project reused the
existing QA runner image without publishing host ports.

The HTTP application deliberately delayed initialization
by 12 seconds. The dependent probe required
condition: service_healthy.

Observed lifecycle:

- Application process started before HTTP readiness.
- Two health checks failed during initialization.
- Successful health check preceded probe startup.
- Probe validated HTTP status 200 and response body.
- Probe and Compose exit codes were 0.
- Application exit code was 137 during teardown.
- Docker reported OOMKilled false.
- Graceful synthetic application shutdown was not established.

A separate detached startup with up --wait completed
in 16 seconds with exit code 0 and running/healthy status.

Container process state, health status, application
readiness and test outcome are distinct concepts.

The existing GAD health check establishes HTTP
availability, not complete dataset readiness.

No additional permanent Compose configuration is required.
Containerized GAD remains conditional on ownership
and endpoint qualification.

Reference:

- https://docs.docker.com/compose/how-tos/startup-order/

## GAD Topology and Ownership Constraints

Verified: 2026-12-18.

The existing DisposableGad manager requires verified local
Docker access, pinned image identity, container ownership,
a dynamically allocated loopback endpoint, database
inspection and recovery evidence.

Native Docker authority verification passed.

The containerized runner had neither an available Docker
CLI nor the default Docker socket. The existing manager
refused Docker provisioning as expected.

Authenticated HTTP transport policy verification:

- Literal loopback IP: allowed.
- localhost hostname: rejected.
- Docker host alias: rejected.
- Compose service hostname: rejected.
- Bridge network IP: rejected.

All five synthetic transport policy checks passed.
No HTTP requests or credentials were used in these checks.

Native disposable GAD lifecycle verification confirmed:

- Exact container ownership.
- Verified loopback endpoint.
- Recovery record creation.
- HTTP readiness.
- Database fingerprint availability.
- Owned container removal.
- Recovery record removal.

All seven lifecycle checks passed.
The development container remained unchanged.

Decision:

Retain native-host sequential GAD execution and qualify
the Docker-independent default regression in the runner.

Containerized GAD remains unsupported under the current
ownership and endpoint contracts. Do not mount the Docker
socket, enable privileged execution or weaken transport
validation to bypass these constraints.

A future alternative topology requires separate design
and qualification of its ownership, endpoint identity,
authenticated transport and recovery mechanisms.

## Networking Failure Investigation and Acceptance

Verified: 2026-12-18.

A disposable Compose application remained operational
while its health endpoint deliberately returned HTTP 503.

Verified failure behavior:

- Application remained running and unhealthy.
- Failed health checks returned exit code 1.
- Dependent QA probe was created but never started.
- Compose returned the expected exit code 1.

Independent peer diagnostics distinguished:

- DNS resolution success.
- Available homepage: HTTP 200.
- Unready health endpoint: HTTP 503.
- Incorrect HTTP path: HTTP 404.
- Incorrect TCP port: connection refused.

The diagnostic probe exited with code 0.

Network exposure verification:

- Actual runtime port bindings were empty.
- Configuration-only candidate without an explicit
  loopback binding was identified and rejected.
- Corrected candidate explicitly bound 127.0.0.1.
- Neither candidate was deployed.

Experimental Compose containers, network and temporary
configuration files were removed.

## Networking Acceptance

Supported execution paths:

- Native-host sequential GAD integration regression.
- Containerized Docker-independent default regression,
  pending full runner qualification in Lesson 7.5.

Containerized GAD remains unqualified.

Existing ownership, recovery, authenticated transport
and security contracts remain unchanged.

Pre-merge regression:

- Native parallel default: 2580 passed, 5 skipped.
- Native sequential GAD matrix: 53 passed.
- No unexpected failures.
