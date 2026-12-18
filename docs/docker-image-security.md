# Docker Image Security and Troubleshooting

## Lesson 7.6.1 - Image Inspection and Dependency Provenance

Verified: 2026-12-18.

### Inspected runner identity

- Runner: agentic-qa-runner:7.5-runner.
- Image ID:
  sha256:a4ad4b7571004f2025f41fe1dd3ab40726f44b47ae40370d4e00134d5edea1d2.
- Recorded source revision:
  20c9e425fff8370bf5fbbe81f92dfdb12a938d74.
- Platform: Linux AMD64.
- OS: Ubuntu 24.04.5 LTS.
- Python: 3.12.3.
- Playwright: 1.65.3.
- Image inspection size: 1118830003 bytes.
- Filesystem layers: 8.
- Build history entries: 20.
- Working directory: /workspace.
- Default execution identity: root.

The source Dockerfile specifies the official Playwright
Python 1.65.3 Noble base pinned by manifest digest:

sha256:59cd210e49bfff2705f50a78ee85563b73f2e2f8875808533c69a3f8d83063f1

### Layer and build history verification

- All five historical base layers match.
- Historical dependency image contains seven layers.
- Dependency COPY and installation layers differ.
- Expected build operations verified in both images.
- Framework source COPY present only in the runner.
- Exact cause of dependency layer divergence unestablished.

### Requirements provenance investigation

The initial raw Git blob comparison failed.

Independent inspection established:

- Committed requirements size: 889 bytes.
- Archived requirements size: 935 bytes.
- Git configuration: core.autocrlf=true.
- Committed file: 46 LF line endings.
- Archived and container files: 46 CRLF line endings.
- No UTF-8 BOM in the inspected files.

Committed and normalized Git blob:

d875e7bdca54414f74a989ed419b9119d9253aba

Archived and container raw Git blob:

37ffa0964de73b4834a2818daa2aabce983e09f4

Archive and container requirements SHA-256:

b5e5b0556f34699019c81d2a787d404428c8c1a1b053b03d8673735ccfc011fb

Both container files matched the reproduced archive.
Both normalized files matched the committed Git blob.

The discrepancy is explained by line-ending conversion.
No dependency declaration changes were observed.

### Installed dependency inventory

Both historical dependency and current runner images:

- Required Python distributions: 46.
- Installed Python distributions: 52.
- Version mismatches: 0.
- Duplicate distribution names: 0.
- Installed system packages: 508.
- Dependency integrity checks passed.

Additional installed Python distributions:

- distlib 0.4.4
- filelock 4.3.1
- pip 26.3
- platformdirs 4.14.8
- python-discovery 1.9.7
- virtualenv 21.15.13

Python name/version inventory SHA-256:

2b7f0a975e4debef0d4b0cf6236c0b76e3e8f3f0982d8521bfbcb7ed51b42260

System package inventory SHA-256:

cc35bf3936a3a8eeba6a5f09ae5af49618e0f129642d0c39255d91dd1c8594eb

Both fingerprints are identical across the inspected images.

Browser executable presence verified:

- Chromium revision 1255.
- Firefox revision 1572.
- WebKit revision 2388.

Six browser executable presence checks passed.
Both final inventory inspection exit codes were zero.

### Acceptance and limitations

Dependency name/version inventory equivalence established
within the inspected scope.

Inventory fingerprints are not package-file integrity
hashes or formal SBOM attestations.

Authenticated upstream provenance and byte-identical
image reproducibility have not been established.

The runner is accepted as the identified image for
subsequent vulnerability scanning.

No image rebuild, new dependency, runtime configuration
change or coding-agent invocation was required.
