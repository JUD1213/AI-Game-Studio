import unittest
import zipfile
from pathlib import Path, PurePosixPath, PureWindowsPath

ROOT = Path(__file__).resolve().parent.parent
ARCHIVE = ROOT / "studio-bootstrap.zip"

REQUIRED = (
    "studio.py",
    "smoke/project.godot",
    "smoke/main.tscn",
    "smoke/tests/test_controls.gd",
)


class BootstrapLayoutTest(unittest.TestCase):
    def setUp(self):
        self.assertTrue(ARCHIVE.is_file(), f"missing {ARCHIVE}")
        self.zf = zipfile.ZipFile(ARCHIVE)
        self.addCleanup(self.zf.close)
        self.names = self.zf.namelist()

    def test_no_duplicate_entries(self):
        seen = set()
        dupes = set()
        for name in self.names:
            if name in seen:
                dupes.add(name)
            seen.add(name)
        self.assertFalse(dupes, f"duplicate entries: {sorted(dupes)}")

    def test_no_absolute_or_traversal_paths(self):
        for name in self.names:
            normalized = name.replace("\\", "/")
            posix = PurePosixPath(normalized)
            self.assertFalse(posix.is_absolute(), f"absolute path: {name}")
            self.assertFalse(
                PureWindowsPath(name).is_absolute() or PureWindowsPath(name).drive,
                f"absolute path: {name}",
            )
            self.assertNotIn("..", posix.parts, f"traversal path: {name}")

    def test_required_files_exist(self):
        names = {n.replace("\\", "/") for n in self.names}
        for required in REQUIRED:
            self.assertIn(required, names, f"missing {required}")

    def test_crc_integrity(self):
        self.assertIsNone(self.zf.testzip())


if __name__ == "__main__":
    unittest.main()
