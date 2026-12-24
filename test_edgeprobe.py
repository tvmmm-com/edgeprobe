import json, unittest
import edgeprobe as ep

class TestEdgeprobe(unittest.TestCase):
    def test_parse_targets(self):
        t = ep.parse_targets("# comment\ncdn.example.com\nedge.example.com:8443\n\n")
        self.assertEqual(t, [("cdn.example.com", 443), ("edge.example.com", 8443)])
    def test_summarise(self):
        s = ep.summarise([10, 12, None, 11], 4)
        self.assertEqual(s["loss_pct"], 25.0)
        self.assertEqual(s["median_ms"], 11)
        self.assertIsNotNone(s["jitter_ms"])
    def test_summarise_all_lost(self):
        s = ep.summarise([None, None], 2)
        self.assertEqual(s["loss_pct"], 100.0)
        self.assertIsNone(s["median_ms"])
    def test_report_formats(self):
        rows = [{"host": "a.example.com", "port": 443, **ep.summarise([5, 6], 2)}]
        self.assertIn("a.example.com", ep.report(rows, "table"))
        self.assertIn("host,port", ep.report(rows, "csv"))
        self.assertEqual(json.loads(ep.report(rows, "json"))[0]["host"], "a.example.com")

if __name__ == "__main__":
    unittest.main()
