import json
import math
import tempfile
import unittest
from pathlib import Path

from cli import brief, read_json, read_returns
from metrics import analyze, calculate, growth, ratio
from evidence import extract
from etf import annualized_return, annualized_volatility, max_drawdown, overlap, benchmark

DATA = Path(__file__).resolve().parent


class MetricsTests(unittest.TestCase):
    def test_known_metrics(self):
        prior, now = read_json(DATA / "statements.json")
        result = analyze(now, prior)
        self.assertAlmostEqual(result["revenue_growth"], 0.15)
        self.assertAlmostEqual(result["gross_margin"], 0.36)
        self.assertEqual(result["fcf"], 115)
        self.assertEqual(result["net_debt"], 230)
        self.assertAlmostEqual(result["operating_margin_change"], 0.01)

    def test_unavailable(self):
        self.assertIsNone(ratio(1, 0))
        self.assertIsNone(growth(10, -5))
        self.assertIsNone(calculate({"ebitda": -1, "debt": 10, "cash": 4})["net_debt_to_ebitda"])

    def test_mismatched_currency(self):
        prior, now = read_json(DATA / "statements.json")
        with self.assertRaises(ValueError):
            analyze(dict(now, currency="SGD"), prior)


class EvidenceTests(unittest.TestCase):
    def test_traceable_evidence(self):
        found = extract(read_json(DATA / "documents.json"))
        demand = next(e for e in found if e["theme"] == "Demand / volume")
        self.assertEqual(demand["source_id"], "EC-01")
        self.assertEqual(demand["passage"], 1)
        self.assertIn("Demand", demand["excerpt"])

    def test_no_matches(self):
        self.assertEqual(extract([{"id":"x","kind":"note","date":"2025-12-31","text":"No other information."}]), [])


class ETFTests(unittest.TestCase):
    def test_return_math(self):
        self.assertAlmostEqual(annualized_return([0.01]*12), 1.01**12-1)
        self.assertAlmostEqual(annualized_volatility([0.01]*12), 0)
        self.assertAlmostEqual(max_drawdown([0.1,-0.2,0.05]), -0.2)
        with self.assertRaises(ValueError):
            annualized_return([-1])

    def test_overlap(self):
        self.assertAlmostEqual(overlap({"a":0.6,"b":0.4},{"a":0.5,"c":0.5}), 0.5)
        with self.assertRaises(ValueError):
            overlap({"a":0.2},{"a":1.0})

    def test_peer_filter_and_aligned_period(self):
        result = benchmark(read_json(DATA/"etfs.json"), read_returns(DATA/"monthly_returns.csv"),
                           read_json(DATA/"holdings.json"), "DEMOA")
        self.assertEqual(result["excluded"], ["DEMOD"])
        self.assertEqual(result["months"], 24)
        self.assertEqual([p["ticker"] for p in result["peers"]], ["DEMOA","DEMOB","DEMOC"])
        self.assertAlmostEqual(result["peers"][0]["holdings_overlap"], 1)

    def test_missing_month(self):
        history = read_returns(DATA/"monthly_returns.csv")
        del history["DEMOB"]["2024-06-30"]
        with self.assertRaises(ValueError):
            benchmark(read_json(DATA/"etfs.json"), history, read_json(DATA/"holdings.json"), "DEMOA")


class IntegrationTests(unittest.TestCase):
    def test_outputs(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            brief(DATA, path, "DEMOA")
            report = json.loads((path/"research_brief.json").read_text())
            self.assertEqual(report["company"], "Northstar Components (fictional)")
            self.assertIn("ETF Peer Benchmarking", (path/"research_brief.md").read_text())
