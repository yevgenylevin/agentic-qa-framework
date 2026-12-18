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

## Lesson 7.6.3 - Vulnerability Classification and Scan Policy

Verified: 2026-12-18.

### High-severity classification

Fourteen high-severity records represent five distinct
vulnerability identifiers.

| Vulnerability | Component | Records | Disposition |
|---------------|-----------|---------|-------------|
| CVE-2026-143951 | D-Bus | 7 | Confirmed affected installed version |
| CVE-2025-3887 | GStreamer | 2 | Confirmed affected installed version |
| CVE-2026-136270 | glibc | 2 | Confirmed affected installed version |
| CVE-2026-150246 | shadow-utils | 2 | Confirmed affected installed version |
| CVE-2025-47273 | setuptools | 1 | Unresolved SBOM-derived finding |

Verified Ubuntu 24.04 fix versions:

- D-Bus: 1.14.10-4ubuntu4.2.
- glibc: 2.39-0ubuntu8.13.
- shadow-utils: 1:4.13+dfsg1-4ubuntu3.4.
- GStreamer: 1.24.2-1ubuntu4+esm1 via Ubuntu Pro ESM Apps.

The GStreamer fix was independently identified through
the official Ubuntu advisory despite the missing fixed
version in the Trivy report.

No Ubuntu Pro adoption or package changes were performed.

Official advisory references:

- https://ubuntu.com/security/CVE-2026-143951
- https://ubuntu.com/security/CVE-2025-3887
- https://ubuntu.com/security/CVE-2026-136270
- https://ubuntu.com/security/CVE-2026-150246
- https://github.com/advisories/GHSA-5rjg-fvgr-3xxf
- https://github.com/advisories/GHSA-h35f-9h28-mq5c
- https://github.com/advisories/GHSA-xmj3-9gf7-h52w

### Exposure investigation

- All 13 reported high-severity OS package versions
  independently confirmed using dpkg-query.
- Inspection container default identity: root.
- No D-Bus system socket or configured session address.
- GStreamer inspection utility absent.
- Account management utilities present.
- Nine setuid entries in inspected directories.

These observations describe the inspection container,
not all possible regression or browser processes.

Controlled workloads and network restrictions may reduce
exposure but do not establish vulnerability remediation.

### Setuptools provenance investigation

- setuptools not installed on the runtime Python path.
- setuptools not importable in the inspected runtime.
- Embedded virtualenv wheels: 82.0.1 and 84.2.1.
- Both wheel versions exceed the CVE-2025-47273 fix
  threshold of 78.1.1.
- Trivy reported two setuptools 70.3.0 metadata records.
- Both records mapped to historical base layers:
  layers 2 and 4.
- Seven SBOM metadata files inspected.
- Nine setuptools component references identified.
- Version 70.3.0 references located in pip and
  virtualenv bundled CycloneDX metadata.

The older executable component was not located.
The finding remains unresolved rather than being
classified as a verified false positive.

The observed embedded wheel versions were not represented
in the earlier Trivy package inventory. Scanner coverage
limitations remain explicit.

The medium and low setuptools findings have platform-
specific macOS filesystem and Windows legacy installation
preconditions respectively. These do not match the
qualified Linux regression workload. Broader applicability
and package-file coverage remain unverified.

### Vulnerability acceptance policy

- Critical and high findings block unconditional acceptance.
- Medium findings receive risk-based review.
- Low findings are recorded and monitored.
- Unknown severity requires classification.
- Unfixed high and critical findings are not suppressed.
- Invalid reports, incorrect image identities, expired
  databases and scanner failures block acceptance.

Accepted exceptions must specify vulnerability, affected
component, version, image identity, supporting evidence,
compensating controls, owner, approval and expiry.

No exceptions approved for the inspected runner.

Database freshness policy:

- Database age must be between zero and 24 hours.
- Current time must precede the declared next update.
- Database fingerprint must remain unchanged during
  controlled evaluation.

The 24-hour threshold is a project policy decision.

### Gate behaviour verification

Existing discovery report reused using Trivy convert.

| Experiment | Findings | Exit code |
|------------|----------|-----------|
| Critical-only control | 0 | 0 |
| High/Critical gate | 14 | 42 |
| Missing-image scan | N/A | 1 |

- Database freshness check passed at 5.03 hours.
- Both filtered reports retained the exact image identity.
- Missing image scan failed without registry fallback.
- No successful report created for the failed scan.
- Original discovery report SHA-256 unchanged.

Exit code 42 identifies matching policy findings in
the controlled experiment. Other nonzero exit codes
fail closed.

The critical-only evaluation is a control, not the
accepted security policy.

Automated CI enforcement remains deferred to Chapter 8.
The database rejection conditions are defined; exhaustive
negative freshness testing remains pending.

### Risk tracking and acceptance

- Open issue: SEC-IMG-001, GitHub #80.
- Strict runner security gate: failed as expected.
- Security policy behaviour: verified.
- Unconditional image security acceptance: blocked.
- Previously qualified functional regression scope retained.
- No image rebuild, package upgrade or approved exception.
- No framework runtime changes or coding-agent invocation.

The policy-definition sublesson is accepted independently
of the unresolved image security findings.

## Lesson 7.6.4 - Container Failure Investigation

Verified: 2026-12-18.

### Experimental isolation

- Exact Lesson 7.5 qualified runner image reused.
- Unique failure lab identity and ownership labels.
- Original container inventory captured.
- No external network access.
- Explicit resource limits.
- No Docker socket mounting or privileged execution.
- Ownership verified before experimental cleanup.

### Container startup failure

A deliberately nonexistent entrypoint was configured.

- Container creation succeeded.
- Docker startup operation exit code: 1.
- Recorded container process exit code: 127.
- Container status: created.
- OCI runtime executable-not-found error recorded.
- OOMKilled: false.
- Experimental container removed.

### Explicit process failure

A valid Python process deliberately returned exit code 7.

- Attached execution exit code: 7.
- Container process exit code: 7.
- Container status: exited.
- Synthetic diagnostic output verified.
- Infrastructure error absent.
- OOMKilled: false.
- Experimental container removed.

### Execution timeout and forced termination

A controlled process ignored the termination signal.

- Startup readiness verified.
- Process remained running after execution deadline.
- Shutdown grace period: one second.
- Docker stop operation exit code: 0.
- Container process exit code: 137.
- Container status: exited.
- OOMKilled: false.
- Experimental container removed.

### Resource exhaustion

A bounded memory allocation exceeded the container limit.

- Memory ceiling: 64 MiB.
- Additional swap disabled.
- Docker resource configuration independently verified.
- cgroup memory.max: 67108864.
- cgroup memory.swap.max: 0.
- Attempted allocation: 128 MiB.
- Attached execution exit code: 137.
- Container process exit code: 137.
- Container status: exited.
- OOMKilled: true.
- Experimental container removed.

Identical process exit codes in the timeout and OOM
experiments represented distinct root causes.

### Browser failure investigation

Identical Chromium probes executed with the qualified
resource budget.

- CPU ceiling: two CPU equivalents.
- Memory ceiling: 3 GiB.
- Additional swap disabled.
- Private shared memory: 512 MiB.
- External networking disabled.

Successful control:

- Chromium version: 159.0.8154.6.
- Browser launch succeeded.
- Synthetic page assertion passed.
- Attached execution and process exit codes: 0.
- OOMKilled: false.

Controlled negative case:

- Browser binaries location deliberately redirected.
- Container and Python startup succeeded.
- Playwright browser executable-not-found error reproduced.
- Browser launch failed before the page assertion.
- Attached execution and process exit codes: 1.
- Docker infrastructure error absent.
- OOMKilled: false.

Both experimental browser containers were removed.
No browser installation or image modification occurred.

### Cleanup verification

- Original container inventory: one container.
- Final container inventory: one container.
- Original and final container identities matched.
- Owned experimental containers removed: 6/6.
- No remaining containers with the experiment ownership label.
- Existing GAD development container preserved.

### Acceptance

Startup, process, timeout, OOM and browser failure
diagnostic procedures verified.

Operation status, process status, container state and
diagnostic evidence must be evaluated independently.

No permanent runtime configuration, dependency or
framework test changes were required.
No image rebuild or coding-agent invocation occurred.

Issue #80 remains open.
Unconditional image security acceptance remains blocked.

## Lesson 7.6.5 - Cleanup, Recovery and Security Acceptance

Verified: 2026-12-18.

### Interrupted controller recovery

- Synthetic ownership record persisted atomically.
- Full container identity recorded before startup.
- Abrupt controller termination reproduced.
- Controller exit code: 23.
- Owned container remained running after interruption.
- Docker context and daemon identity independently verified.
- Container name, ID, image and ownership label matched.
- Network and storage isolation independently verified.
- Owned container stopped and removed.
- Original container inventory restored.
- Temporary recovery record and directory removed.

Complete host shutdown and Docker daemon loss recovery
were not part of this experiment.

### Controlled test failure classification

- Disposable synthetic Pytest assertion executed.
- One expected failed assertion in 0.04 seconds.
- Attached execution and process exit codes: 1.
- Docker infrastructure error absent.
- OOMKilled: false.
- Experimental container removed.

The test failure remains distinct from container startup,
resource exhaustion and browser provisioning failures.

### Mandatory integration regression

Existing qualified Lesson 7.5 runner reused after
independent runtime source equivalence verification.

- Native dependency integrity: passed.
- Native compilation: passed.
- Container dependency integrity: passed.
- Container compilation: passed.

| Execution | Passed | Skipped | Duration |
|-----------|--------|---------|----------|
| Native parallel | 2580 | 5 | 154.87 seconds |
| Container parallel | 2584 | 1 | 146.52 seconds |
| Native sequential GAD | 53 | 0 | 147.41 seconds |
| Total | 5217 | 6 | 448.80 seconds |

All regression exit codes: zero.
Container regression OOMKilled: false.

No unexpected failures.
The controlled assertion failure is excluded from the
successful regression totals.

### Final resource and artifact verification

- Original and final container inventories matched.
- Existing GAD development container preserved.
- Six historical GAD recovery record identities and
  SHA-256 fingerprints remained unchanged.
- Discovery report SHA-256 reconfirmed.
- Vulnerability database SHA-256 reconfirmed.
- Temporary scanner directory ownership verified.
- No reparse points detected in the owned directory.
- Portable scanner, database and raw scan artifacts removed.
- Historical Trivy and runner images preserved.
- Git whitespace validation passed.

No raw scan reports were committed to the repository.
A future remediation verification requires a new scan
with a sufficiently fresh vulnerability database.

### Final acceptance disposition

Image inspection, vulnerability scanning, security policy
behaviour, failure investigation and ownership-aware
recovery are accepted within the tested scope.

Functional integration regression passed.

The existing image failed the strict HIGH/CRITICAL
security gate. Unconditional security acceptance and
image promotion remain blocked under issue #80.

No vulnerability exceptions approved.
No general claim of image security or remediation.

No runtime, framework dependency or test changes.
No image rebuild or coding-agent invocation.
ARCH-008 remains open pending subsequent acceptance.

Lesson 7.7 will complete integration reconciliation,
clean-build verification and the CI/CD handoff contract.
