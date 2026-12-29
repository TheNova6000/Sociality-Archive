"""The checks around the daily update: a bad analysis is refused, and a locked file leaves the old files in place."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).parents[1]))
import update


def write(folder, articles, stories=1, lines=None):
    folder.mkdir(exist_ok=True)
    (folder / "search-urls.json").write_text(json.dumps([str(i) for i in range(articles)]))
    (folder / "search.tsv").write_text("x\n" * (articles if lines is None else lines))
    (folder / "events.json").write_text(json.dumps({"events": [{}] * stories}))


class Update(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.old, self.new, self.keep = (Path(temp.name) / n for n in ("old", "new", "keep"))
        write(self.old, 100)

    def test_growth_is_accepted(self):
        write(self.new, 120, 7)
        self.assertEqual(update.check(self.old, self.new), (120, 7))

    def test_bad_analysis_is_refused(self):
        for case in ({"articles": 50}, {"articles": 120, "stories": 0}, {"articles": 120, "lines": 119}):
            write(self.new, **case)
            with self.subTest(case), self.assertRaises(RuntimeError):
                update.check(self.old, self.new)

    def test_locked_file_puts_everything_back(self):
        write(self.new, 120)
        real = update.os.replace

        def replace(a, b):
            if Path(b).name == "search.tsv":
                raise PermissionError("in use")
            real(a, b)
        with mock.patch.object(update.os, "replace", replace), self.assertRaises(OSError):
            update.swap(self.old, self.new, self.keep)
        self.assertEqual(len(json.loads((self.old / "search-urls.json").read_text())), 100)
        self.assertEqual((self.old / "events.json").read_text(), (self.keep / "events.json").read_text())

    def test_server_address_is_hidden(self):
        bad = update.start([update.PYTHON, "-c", "import sys; sys.exit('no route to me@host')"])
        with self.assertRaises(RuntimeError) as caught:
            update.finish(bad, "copy", ("me@host",))
        self.assertNotIn("me@host", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
