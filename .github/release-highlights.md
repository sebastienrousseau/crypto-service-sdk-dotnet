<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->
<!-- SPDX-FileCopyrightText: 2026 Sebastien Rousseau -->
<!--
The hand-written Highlights of the next GitHub release: 2 to 4 bullets,
each "* **Headline**: one or two plain sentences.", no em dashes.
scripts/release-notes.sh puts them under "## Highlights ⭐️" and composes
the rest. Rewrite it in the release preparation of every version.
-->
* **In lockstep with Crypto Service 0.0.41**: verified end to end against `crypto-server` at `a80399ea43a0f526e23bfb451e679a3ad45586d6` and its shared conformance kit.
* **Hardened transport and argument validation**: the client refuses line breaks or NULs in header values and base URLs carrying user info, a query or a fragment, and `RequestAsync` raises `ArgumentException` for invalid HTTP method tokens.
* **Reproducible release assets and weekly verification**: `scripts/normalise-release.py` pins archive entry timestamps and CycloneDX SBOM metadata to the tagged commit, backed by unit tests and a weekly rebuild workflow.
* **Assurance case and complete exception docs**: adds `docs/ASSURANCE.md`, the November 2026 security review, the vulnerability response process in `SECURITY.md`, and `FormatException` XML documentation on all 17 `Get*Bytes()` accessors.
