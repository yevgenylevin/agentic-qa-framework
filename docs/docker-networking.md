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
