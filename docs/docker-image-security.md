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

## Lesson 7.6.2 - Vulnerability Scanning

Verified: 2026-12-18.

### Scanner selection and acquisition

- Trivy 0.77.0, official Windows AMD64 release.
- Apache 2.0 license.
- Portable executable downloaded to an owned temporary
  directory outside the repository.
- Release ZIP SHA-256 independently matched GitHub
  release asset metadata:

  a9edb7f1fa8cc1617368dc9012a949448f37e0649f3995028bf15d0915115ceb

- Executable version verification exit code: 0.
- Independent cryptographic signature not verified.
- Existing historical Trivy container image preserved.
- No permanent installation or Docker socket mounting.

The DevOps reference Jenkinsfile Trivy scanning pattern
was reviewed read-only. Its critical-only failure gate
was not adopted for the discovery scan.

### Vulnerability database

- Database repository: mirror.gcr.io/aquasec/trivy-db:2.
- Database schema: 2.
- Updated: 2026-12-18 07:06:25 UTC.
- Downloaded: 2026-12-18 11:27:01 UTC.
- Next update: 2026-12-19 07:06:25 UTC.
- Database acquisition exit code: 0.
- Database fresh relative to its next update at scan time.

Database SHA-256:

6e5e24f6085fd612f1af2cbd996c32e260d39c1b60a56ba36ef2b1cf29be5eb8

The database fingerprint remained unchanged after scanning.

### Scan configuration

- Exact Lesson 7.6.1 runner image ID selected.
- Local Docker Engine image source only.
- Linux AMD64.
- Vulnerability scanning only.
- OS and library package detection.
- All severity levels included.
- Unfixed vulnerabilities included.
- Empty configuration and ignore files.
- No TRIVY environment overrides detected.
- Database update disabled during scanning.
- Offline dependency identification enabled.
- Telemetry disabled.
- Discovery exit code policy: zero for findings.
- JSON schema version 2.
- Image identity independently matched.
- Scan duration: 71.79 seconds.
- Scan execution exit code: 0.

### Scan findings

| Ecosystem | Packages | Critical | High | Medium | Low | Total |
|-----------|----------|----------|------|--------|-----|-------|
| Ubuntu    | 508      | 0        | 13   | 1018   | 56  | 1087  |
| Python    | 89       | 0        | 1    | 1      | 1   | 3     |
| Node.js   | 2        | 0        | 0    | 0      | 0   | 0     |
| Total     | 599      | 0        | 14   | 1019   | 57  | 1090  |

Unknown-severity findings: zero.

Counts represent scanner records, not necessarily unique
components or unique vulnerability identifiers.

Scan report SHA-256:

951fd0ef7ec22e56c3a502c6d4fa32b82348a4e2a34b50db60b2c6c3c1a8e587

### Scanner coverage reconciliation

- Detected OS package count matches the historical
  inventory of 508 installed packages.
- Python scanner records: 89.
- Unique Python name/version pairs: 66.
- Runtime name/version pairs matched: 52/52.
- Missing runtime distributions: 0.
- Additional scanner name/version pairs: 14.
- Repeated Python package records: 23.

The additional package origins remain subject to
classification and applicability investigation.

Two third-party SBOM accuracy warnings were observed.
These warnings are retained as detection limitations.

Complete browser binary vulnerability coverage and
package-file integrity remain unverified.

### Acceptance and retention

Vulnerability scan execution and structured reporting
accepted within the tested scope.

Findings do not establish exploitability or remediation
requirements without further classification.

Security acceptance remains pending Lesson 7.6.3.

The scanner, database and report remain in the owned
temporary directory for subsequent exercises.
Raw scan artifacts are not committed to the repository.

No runner rebuild, package upgrade, framework dependency
change or coding-agent invocation was required.
