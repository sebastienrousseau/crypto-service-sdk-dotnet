<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->
<!-- SPDX-FileCopyrightText: 2026 Sebastien Rousseau -->

# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).
The version follows the Crypto Service suite and moves by `0.0.1`.

## [0.0.42] - 2026-12-05

### Changed

- Pinned `ci/server.ref` to `eaa8100f0afc73fb1475401c59dc3b266a540653`
  (`crypto-service` main with its v0.0.42 work merged), in lockstep
  with the suite. The OpenAPI document and the conformance kit are
  unchanged from 0.0.41, so the client's public API and behaviour are
  unchanged; nothing else changed beyond the version.

## [0.0.41] - 2026-11-30

### Security

- The client refuses an API key, a token or a `traceparent` holding a
  line break or a NUL, and `RequestAsync` a media type holding one:
  `HttpClient` sent such a value as is, injecting a header into every
  request (security review SR-1).
- The client refuses a base URL with user info, a query or a fragment.
  User info appeared in `ToString()`, and a query or a fragment sent
  every call to the server's root path; the options now redact user
  info when described (SR-2).
- A publishing run of the release workflow must start from its tag, and
  must build with exactly the .NET SDK `global.json` pins (SR-3, SR-4).

### Added

- `docs/ASSURANCE.md`, the assurance case: threat model, trust
  boundaries, secure design principles and common weaknesses, each
  with the code and tests behind it.
- `docs/security-review-2026-11.md`, the first recorded security
  review, with its findings and their disposition.
- The vulnerability response process in `SECURITY.md`: acknowledgement,
  triage, fix and release, advisory and CVE, coordinated disclosure and
  credit.
- Reproducible release assets: `scripts/normalise-release.py` pins the
  zip entry times and the SBOM's serial number and timestamp to the
  tagged commit, `scripts/reproduce-release.sh` rebuilds a release and
  compares it byte for byte (`docs/REPRODUCING.md`), unit tests cover
  normalisation (`scripts/tests/test_normalise_release.py`, #8), and
  `.github/workflows/reproduce.yml` checks weekly that the latest
  release still rebuilds (#9).
- XML `<exception cref="FormatException">` documentation and tests for
  all 17 `Get*Bytes()` result accessors (#6).
- `SPDX-FileCopyrightText` beside the licence identifier in every
  source file.

### Changed

- Pinned `ci/server.ref` to `a80399ea43a0f526e23bfb451e679a3ad45586d6`
  (`crypto-service` `v0.0.41`), and updated `SonarAnalyzer.CSharp` to
  `10.37.0.15768`, `cyclonedx` to `6.3.2`, `github/codeql-action` to
  `4.39.4`, and `ossf/scorecard-action` to `2.6.0` (#13, #14, #15).
- The roadmap looks a year ahead and lists the non-goals.
- The README and the getting-started page no longer say the package is
  not yet on NuGet; the ApiCompat check now compares with the
  published 0.0.40.

### Fixed

- `RequestAsync` throws `ArgumentException` naming `method`, rather than
  an undocumented `FormatException`, when the HTTP method is not a valid
  token (#7).

## [0.0.40] - 2026-11-16

### Added

- `CryptoServiceClient`: one async method per v2 operation of the
  crypto-server OpenAPI document (59 of 59), plus `GetServiceInfoAsync`,
  `HealthAsync`, `LiveAsync` and `ReadyAsync`, and `RequestAsync` for
  any other route. The v1 routes and `/metrics` are excluded.
- Typed requests and results with the wire's encodings kept, and
  `Get*Bytes()` accessors for binary fields; `KmsEncryptRequest.FromText`
  and `FromBytes` state the encoding.
- The suite's resilience contract: per-attempt `Timeout` (30 s),
  optional `Deadline`, opt-in retries (`RetryOptions`: 0 retries,
  200 ms, 2 s) with full-jitter backoff and `Retry-After`, the
  retry-safety table of the TypeScript SDK, W3C `traceparent`, a pooled
  `SocketsHttpHandler` with HTTP/2 negotiation and no redirects.
- The error model: `CryptoApiException` with the RFC 9457
  `ProblemDetails`, `CryptoTransportException` with `TimedOut`, both
  `CryptoServiceException`.
- The conformance kit of crypto-service at
  `3e8ecfd757e3577011953d8b47677f4c003426fb`, run in CI through the
  public methods; unit tests at 100 % line and branch coverage, FsCheck
  properties, two SharpFuzz targets, BenchmarkDotNet scenarios, six
  examples, the manual and the release workflow (NuGet trusted
  publishing).
