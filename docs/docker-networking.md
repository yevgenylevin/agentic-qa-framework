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
