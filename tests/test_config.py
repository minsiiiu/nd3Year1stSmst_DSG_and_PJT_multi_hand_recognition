import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from UI.config import configured_path


class ConfiguredPathTests(unittest.TestCase):
    def test_explicit_missing_path_is_reported_without_legacy_fallback(self):
        with TemporaryDirectory() as directory:
            legacy = Path(directory) / "legacy.pth"
            legacy.touch()
            explicit = Path(directory) / "configured.pth"
            with patch.dict(os.environ, {"TOUCHFREE_MODEL_PATH": str(explicit)}):
                self.assertEqual(configured_path("TOUCHFREE_MODEL_PATH", legacy), explicit)

    def test_first_existing_fallback_is_used_when_override_is_empty(self):
        with TemporaryDirectory() as directory:
            missing = Path(directory) / "missing.pth"
            legacy = Path(directory) / "legacy.pth"
            legacy.touch()
            with patch.dict(os.environ, {"TOUCHFREE_MODEL_PATH": ""}):
                self.assertEqual(configured_path("TOUCHFREE_MODEL_PATH", missing, legacy), legacy)

    def test_first_candidate_is_used_for_missing_asset_message(self):
        with TemporaryDirectory() as directory:
            missing = Path(directory) / "missing.pth"
            with patch.dict(os.environ, {"TOUCHFREE_MODEL_PATH": ""}):
                self.assertEqual(configured_path("TOUCHFREE_MODEL_PATH", missing), missing)


if __name__ == "__main__":
    unittest.main()
