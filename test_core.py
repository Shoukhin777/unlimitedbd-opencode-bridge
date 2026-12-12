# Created and owned by Shoukhin.
import unittest,json,copy,tempfile
from pathlib import Path
from unittest.mock import patch,MagicMock
from core import run
E=json.loads(Path(__file__).with_name("example.json").read_text())
class Tests(unittest.TestCase):
    def test_text(self):
        self.assertEqual(run(E)["sessions"][0]["texts"],["Example summary."])
    def test_count(self):
        self.assertEqual(run(E)["sessions"][0]["counts"]["step_start"],1)
    def test_tool(self):
        d=copy.deepcopy(E);d["events"].append(dict(type="tool_use",sessionID="demo-session",part={"command":"not executed"}));self.assertEqual(run(d)["sessions"][0]["counts"]["tool_use"],1)
    def test_error(self):
        d=copy.deepcopy(E);d["events"].append(dict(type="error",sessionID="demo-session"));self.assertTrue(run(d)["sessions"][0]["has_error"])
    def test_unknown(self):
        d=copy.deepcopy(E);d["events"].append(dict(type="new_event",sessionID="demo-session"));self.assertEqual(run(d)["unknown_events"],{"new_event":1})
    def test_file(self):
        from core import read_events
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"events.jsonl";p.write_text("\n".join(json.dumps(x) for x in E["events"]));self.assertEqual(read_events(p),run(E))
