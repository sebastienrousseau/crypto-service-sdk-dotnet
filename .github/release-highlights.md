<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->
<!-- SPDX-FileCopyrightText: 2026 Sebastien Rousseau -->
<!--
The hand-written Highlights of the next GitHub release: 2 to 4 bullets,
each "* **Headline**: one or two plain sentences.", no em dashes.
scripts/release-notes.sh puts them under "## Highlights ⭐️" and composes
the rest. Rewrite it in the release preparation of every version.
-->
* **In lockstep with Crypto Service 0.0.42**: verified end to end against `crypto-server` at `f70ed91754298cc948183ed51825e0f5de62d404` and its shared conformance kit.
* **No API change**: the OpenAPI document and the conformance kit are byte-identical to 0.0.41, so code written against 0.0.41 works unchanged, and ApiCompat checks the public API against the published 0.0.41 package.
