import json
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import sec_arxiv_rag_mcp as mod  # noqa: E402


class TestSecArxivRagMcp(unittest.TestCase):
    def test_zero_arg_defaults_to_mcp_stdio(self):
        req = json.dumps({"jsonrpc": "2.0", "id": 99, "method": "initialize"}) + "\n"
        r = subprocess.run([sys.executable, str(ROOT / "sec_arxiv_rag_mcp.py")], input=req, capture_output=True, text=True, encoding="utf-8", check=True)
        self.assertEqual(json.loads(r.stdout.strip())["result"]["serverInfo"]["version"], "0.2.2")

    def test_store_urls_valid(self):
        self.assertEqual(mod.SEC_STORE_URL, "https://apify.com/ponderable_zeitgeist/sec-edgar-financial-filings-ai-rag-extractor")
        self.assertEqual(mod.ARXIV_STORE_URL, "https://apify.com/ponderable_zeitgeist/arxiv-pubmed-research-paper-rag-extractor")

    def test_embedded_demo_fallback_when_installed_as_wheel(self):
        with patch.object(mod, "ROOT", Path("Z:/nonexistent_wheel_site_packages")):
            sec = mod._load_demo("sec_edgar_sample.json")
            pap = mod._load_demo("arxiv_pubmed_sample.json")
            self.assertEqual(sec[0]["ticker"], "NVDA")
            self.assertEqual(pap[0]["sourceDb"], "arXiv")

    def test_sec_and_peers_demo_cli(self):
        r_sec = subprocess.run(
            [sys.executable, str(ROOT / "sec_arxiv_rag_mcp.py"), "sec", "NVDA", "--demo", "--format", "markdown"],
            capture_output=True, text=True, encoding="utf-8", check=True
        )
        self.assertIn("| **NVDA** | `10-Q` |", r_sec.stdout)
        self.assertIn("$215.94B", r_sec.stdout)

        r_peers = subprocess.run(
            [sys.executable, str(ROOT / "sec_arxiv_rag_mcp.py"), "peers", "NVDA", "MSFT", "--demo", "--format", "markdown"],
            capture_output=True, text=True, encoding="utf-8", check=True
        )
        self.assertIn("| **NVDA** | NVIDIA CORP |", r_peers.stdout)
        self.assertIn("| **MSFT** | MICROSOFT CORP |", r_peers.stdout)

    def test_papers_demo_cli(self):
        r_pap = subprocess.run(
            [sys.executable, str(ROOT / "sec_arxiv_rag_mcp.py"), "papers", "--demo", "--format", "markdown"],
            capture_output=True, text=True, encoding="utf-8", check=True
        )
        self.assertIn("AR-RAG: Autoregressive Retrieval Augmentation", r_pap.stdout)
        self.assertIn("| **PubMed** |", r_pap.stdout)

    def test_mcp_jsonrpc_handshake_and_all_3_tools(self):
        init_resp = mod.handle_mcp_request({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
        self.assertEqual(init_resp["result"]["serverInfo"]["name"], "sec-edgar-arxiv-rag-mcp")
        self.assertEqual(init_resp["result"]["serverInfo"]["version"], "0.2.2")

        tools_resp = mod.handle_mcp_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        names = [t["name"] for t in tools_resp["result"]["tools"]]
        self.assertEqual(names, ["extract_sec_edgar_filings", "compare_sec_financial_peers", "search_arxiv_pubmed_rag"])

        c1 = mod.handle_mcp_request({
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "extract_sec_edgar_filings", "arguments": {"tickers_or_ciks": ["NVDA"], "demo": True}},
        })
        self.assertFalse(c1["result"]["isError"])
        self.assertEqual(json.loads(c1["result"]["content"][0]["text"])[0]["ticker"], "NVDA")

        c2 = mod.handle_mcp_request({
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {"name": "compare_sec_financial_peers", "arguments": {"tickers_or_ciks": ["NVDA", "MSFT"], "demo": True}},
        })
        self.assertFalse(c2["result"]["isError"])
        self.assertEqual(json.loads(c2["result"]["content"][0]["text"])["companiesCompared"], 2)

        c3 = mod.handle_mcp_request({
            "jsonrpc": "2.0",
            "id": 5,
            "method": "tools/call",
            "params": {"name": "search_arxiv_pubmed_rag", "arguments": {"queries": ["rag"], "demo": True}},
        })
        self.assertFalse(c3["result"]["isError"])
        self.assertEqual(len(json.loads(c3["result"]["content"][0]["text"])), 2)



    def test_direct_xbrl_and_ixbrl_parser(self):
        fake_facts = {
            "facts": {
                "us-gaap": {
                    "Revenues": {
                        "units": {
                            "USD": [
                                {"val": 100000000.0, "start": "2024-01-01", "end": "2024-12-31", "form": "10-K", "fp": "FY", "filed": "2025-02-15"},
                                {"val": 125000000.0, "start": "2025-01-01", "end": "2025-12-31", "form": "10-K", "fp": "FY", "filed": "2026-02-15"},
                            ]
                        }
                    },
                    "OperatingIncomeLoss": {
                        "units": {
                            "USD": [
                                {"val": 25000000.0, "start": "2025-01-01", "end": "2025-12-31", "form": "10-K", "fp": "FY", "filed": "2026-02-15"}
                            ]
                        }
                    },
                    "NetIncomeLoss": {
                        "units": {
                            "USD": [
                                {"val": 20000000.0, "start": "2025-01-01", "end": "2025-12-31", "form": "10-K", "fp": "FY", "filed": "2026-02-15"}
                            ]
                        }
                    },
                }
            }
        }
        snap = mod.parse_xbrl_companyfacts(fake_facts)
        self.assertEqual(snap["revenueUsd"], 125000000.0)
        self.assertEqual(snap["revenueYoyPct"], 25.0)
        self.assertEqual(snap["operatingMarginPct"], 20.0)
        chunks = mod._strip_ixbrl_to_chunks(
            "<html><body><div>Item 7. Management Discussion and Analysis</div>"
            "<p>" + ("Revenue grew strongly across data center segments with expanding operating leverage. " * 4) + "</p></body></html>"
        )
        self.assertTrue(len(chunks) >= 1)
        self.assertIn("Item 7", chunks[0][0])
        rep = mod.compare_sec_financial_peers(["NVDA", "MSFT"], demo=True, token="")
        self.assertEqual(
            rep["oneClickCloudBatchUrl"],
            "https://console.apify.com/actors/ponderable_zeitgeist~sec-edgar-financial-filings-ai-rag-extractor/input",
        )
        self.assertIn(rep["oneClickCloudBatchUrl"], mod.render_peers_markdown(rep))


if __name__ == "__main__":
    unittest.main()
