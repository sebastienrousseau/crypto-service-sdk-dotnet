# SPDX-License-Identifier: Apache-2.0 OR MIT
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
"""Unit tests for scripts/normalise-release.py."""

from __future__ import annotations

import importlib.util
import io
import json
import re
import tempfile
import unittest
import zipfile
from pathlib import Path

SCRIPT_PATH = Path(__file__).resolve().parents[1] / "normalise-release.py"
SPEC = importlib.util.spec_from_file_location("normalise_release", SCRIPT_PATH)
assert SPEC is not None and SPEC.loader is not None
normalise = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(normalise)

URN_UUID_RE = re.compile(
    r"^urn:uuid:[0-9a-f]{8}-[0-9a-f]{4}-5[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"
)
EPOCH = 1794908956  # 2026-11-17T09:49:16Z


def build_zip(date_time: tuple[int, int, int, int, int, int]) -> bytearray:
    """Build a small multi-entry zip archive stamped with the given DOS tuple."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        first = zipfile.ZipInfo("lib/net10.0/CryptoService.Sdk.dll", date_time)
        first.compress_type = zipfile.ZIP_DEFLATED
        zf.writestr(first, b"deterministic-dll-bytes")
        second = zipfile.ZipInfo("CryptoService.Sdk.nuspec", date_time)
        second.compress_type = zipfile.ZIP_DEFLATED
        zf.writestr(second, b"<package><metadata/></package>")
    return bytearray(buf.getvalue())


class NormaliseReleaseTests(unittest.TestCase):
    """Verify archive timestamp normalisation and CycloneDX SBOM pinning."""

    def test_stamp_zip_unifies_archives_built_at_different_times(self) -> None:
        earlier = build_zip((2026, 11, 16, 8, 15, 4))
        later = build_zip((2026, 11, 30, 21, 42, 58))
        self.assertNotEqual(earlier, later)

        normalise.stamp_zip(earlier, EPOCH)
        normalise.stamp_zip(later, EPOCH)

        self.assertEqual(bytes(earlier), bytes(later))
        with zipfile.ZipFile(io.BytesIO(earlier), "r") as zf:
            self.assertIsNone(zf.testzip())
            self.assertEqual(
                zf.read("lib/net10.0/CryptoService.Sdk.dll"),
                b"deterministic-dll-bytes",
            )
            for info in zf.infolist():
                self.assertEqual(info.date_time, (2026, 11, 17, 9, 49, 16))

    def test_stamp_zip_is_idempotent_and_rejects_corrupt_archives(self) -> None:
        archive = build_zip((2026, 11, 20, 12, 0, 0))
        normalise.stamp_zip(archive, EPOCH)
        once = bytes(archive)
        normalise.stamp_zip(archive, EPOCH)
        self.assertEqual(bytes(archive), once)

        self.assertEqual(normalise.dos_time(0), normalise.dos_time(315532800))
        with self.assertRaises(ValueError):
            normalise.stamp_zip(bytearray(b"not a zip"), EPOCH)

    def test_pin_sbom_derives_deterministic_urn_uuid_from_content(self) -> None:
        first = {
            "bomFormat": "CycloneDX",
            "specVersion": "1.6",
            "serialNumber": "urn:uuid:11111111-1111-4111-8111-111111111111",
            "version": 1,
            "metadata": {"timestamp": "2026-11-16T00:00:00Z"},
            "components": [{"name": "CryptoService.Sdk", "version": "0.0.41"}],
        }
        second = {
            **first,
            "serialNumber": "urn:uuid:22222222-2222-4222-8222-222222222222",
            "metadata": {"timestamp": "2026-11-30T15:00:00Z"},
        }
        different = {
            **first,
            "components": [{"name": "CryptoService.Sdk", "version": "0.0.42"}],
        }

        pinned_first = normalise.pin_sbom(first, EPOCH)
        pinned_second = normalise.pin_sbom(second, EPOCH)
        pinned_different = normalise.pin_sbom(different, EPOCH)

        self.assertEqual(pinned_first, pinned_second)
        self.assertEqual(
            pinned_first["metadata"]["timestamp"], "2026-11-17T09:49:16Z"
        )
        self.assertRegex(pinned_first["serialNumber"], URN_UUID_RE)
        self.assertNotEqual(
            pinned_first["serialNumber"], pinned_different["serialNumber"]
        )

    def test_main_normalises_directory_in_place_idempotently(self) -> None:
        self.assertEqual(normalise.main(["normalise-release.py"]), 2)
        with tempfile.TemporaryDirectory() as tmp:
            dist = Path(tmp)
            nupkg = dist / "CryptoService.Sdk.0.0.41.nupkg"
            snupkg = dist / "CryptoService.Sdk.0.0.41.snupkg"
            sbom = dist / "CryptoService.Sdk.0.0.41.cdx.json"
            nupkg.write_bytes(build_zip((2026, 11, 30, 10, 0, 0)))
            snupkg.write_bytes(build_zip((2026, 11, 30, 10, 5, 0)))
            sbom.write_text(
                json.dumps({"bomFormat": "CycloneDX", "specVersion": "1.6"}),
                encoding="utf-8",
            )

            self.assertEqual(
                normalise.main(["normalise-release.py", str(dist), str(EPOCH)]), 0
            )
            snapshot = {p.name: p.read_bytes() for p in dist.iterdir()}
            self.assertEqual(
                normalise.main(["normalise-release.py", str(dist), str(EPOCH)]), 0
            )
            self.assertEqual(
                {p.name: p.read_bytes() for p in dist.iterdir()}, snapshot
            )


if __name__ == "__main__":
    unittest.main()
