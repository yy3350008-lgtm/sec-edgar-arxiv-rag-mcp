#!/usr/bin/env python3
"""SEC EDGAR 10-K/10-Q/8-K XBRL Filings RAG & arXiv / PubMed / OpenAlex Paper RAG — Zero-Dependency CLI, GitHub Action & MCP Server."""
from __future__ import annotations

import argparse
import copy
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

__version__ = "0.2.2"

for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        try:
            _stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


SEC_EDGAR_ACTOR = "ponderable_zeitgeist~sec-edgar-financial-filings-ai-rag-extractor"
ARXIV_PUBMED_ACTOR = "ponderable_zeitgeist~arxiv-pubmed-research-paper-rag-extractor"
SEC_STORE_URL = "https://apify.com/ponderable_zeitgeist/sec-edgar-financial-filings-ai-rag-extractor"
ARXIV_STORE_URL = "https://apify.com/ponderable_zeitgeist/arxiv-pubmed-research-paper-rag-extractor"
ROOT = Path(__file__).resolve().parent

_EMBEDDED_DEMO_FIXTURES: dict[str, list[dict[str, Any]]] = {
    "sec_edgar_sample.json": [
        {
            "ticker": "NVDA",
            "cik": "0001045810",
            "companyName": "NVIDIA CORP",
            "exchange": "Nasdaq",
            "sicCode": "3674",
            "sicDescription": "Semiconductors & Related Devices",
            "fiscalYearEnd": "0131",
            "formType": "10-Q",
            "accessionNumber": "0001045810-26-000101",
            "filingDate": "2026-12-09",
            "reportDate": "2026-10-25",
            "filingUrl": "https://www.sec.gov/Archives/edgar/data/1045810/000104581026000101/nvda-20261025.htm",
            "revenueUsd": 215938000000,
            "revenueYoyPct": 65.47,
            "netIncomeUsd": 120067000000,
            "netIncomeYoyPct": 64.75,
            "operatingIncomeUsd": 130387000000,
            "operatingMarginPct": 60.38,
            "cashAndEquivalentsUsd": 10605000000,
            "totalAssetsUsd": 206803000000,
            "totalLiabilitiesUsd": 49510000000,
            "dilutedEps": 4.90,
            "chunkIndex": 1,
            "chunkId": "sec-nvda-f33fe3cf781ee95c",
            "mcpResourceUri": "sec://NVDA/10-Q/0001045810-26-000101#chunk-1",
            "secItemSection": "10-Q Condensed Consolidated Financial Statements",
            "estimatedTokens": 412,
            "markdownChunk": (
                "| Three Months Ended Oct 25, 2026 ($M) | Three Months Ended Oct 26, 2025 ($M) |\n"
                "|---|---|\n"
                "| Revenue: 115,844 | Revenue: 57,006 |\n"
                "| Gross profit: 86,676 | Gross profit: 41,849 |\n"
                "| Operating income: 77,520 | Operating income: 36,010 |\n"
                "| Net income: 65,287 | Net income: 31,910 |\n"
                "| Diluted EPS: 2.70 | Diluted EPS: 1.30 |"
            ),
        },
        {
            "ticker": "MSFT",
            "cik": "0000789019",
            "companyName": "MICROSOFT CORP",
            "exchange": "Nasdaq",
            "sicCode": "7372",
            "sicDescription": "Services-Prepackaged Software",
            "fiscalYearEnd": "0630",
            "formType": "10-Q",
            "accessionNumber": "0000950170-26-088412",
            "filingDate": "2026-10-29",
            "reportDate": "2026-09-30",
            "filingUrl": "https://www.sec.gov/Archives/edgar/data/789019/000095017026088412/msft-20260930.htm",
            "revenueUsd": 281724000000,
            "revenueYoyPct": 16.04,
            "netIncomeUsd": 101832000000,
            "netIncomeYoyPct": 14.80,
            "operatingIncomeUsd": 128528000000,
            "operatingMarginPct": 45.62,
            "cashAndEquivalentsUsd": 20840000000,
            "totalAssetsUsd": 533898000000,
            "totalLiabilitiesUsd": 241890000000,
            "dilutedEps": 13.64,
            "chunkIndex": 1,
            "chunkId": "sec-msft-a91c44de1920bc11",
            "mcpResourceUri": "sec://MSFT/10-Q/0000950170-26-088412#chunk-1",
            "secItemSection": "Item 2. Management's Discussion and Analysis (Cloud & AI)",
            "estimatedTokens": 388,
            "markdownChunk": (
                "Microsoft Cloud revenue increased 22% year-over-year driven by Azure AI infrastructure "
                "and Copilot enterprise seat expansion, maintaining an operating margin of 45.6%."
            ),
        },
    ],
    "arxiv_pubmed_sample.json": [
        {
            "impactScore": 41,
            "sourceDb": "arXiv",
            "matchedQuery": "retrieval augmented generation benchmark",
            "externalId": "2506.06962v3",
            "title": "AR-RAG: Autoregressive Retrieval Augmentation for Image Generation",
            "authors": ["Jingyuan Qi", "Zhiyang Xu", "Qifan Wang", "Lifu Huang"],
            "publishedDate": "2025-06-08",
            "publicationYear": 2025,
            "venue": "arXiv (cs.CV)",
            "doi": "",
            "citationCount": 14,
            "pdfUrl": "https://arxiv.org/pdf/2506.06962v3.pdf",
            "paperUrl": "https://arxiv.org/abs/2506.06962v3",
            "abstract": (
                "We introduce Autoregressive Retrieval Augmentation (AR-RAG), a novel paradigm that enhances "
                "generation by autoregressively incorporating k-nearest neighbor retrievals at the patch level "
                "via Distribution-Augmentation in Decoding (DAiD) and Feature-Augmentation in Decoding (FAiD)."
            ),
            "subjects": ["cs.CV", "cs.AI"],
            "chunkId": "paper-63a1f3a730b1232f",
            "mcpResourceUri": "paper://arxiv/2506.06962v3",
            "estimatedTokens": 421,
            "bibtex": (
                "@article{qi2025_63a1f,\n"
                "  title = {AR-RAG: Autoregressive Retrieval Augmentation for Image Generation},\n"
                "  author = {Jingyuan Qi and Zhiyang Xu and Qifan Wang and Lifu Huang},\n"
                "  year = {2025},\n"
                "  journal = {arXiv (cs.CV)},\n"
                "  url = {https://arxiv.org/abs/2506.06962v3}\n}"
            ),
            "markdownRagChunk": (
                "### AR-RAG: Autoregressive Retrieval Augmentation for Image Generation (2025)\n"
                "- **Source**: arXiv | **Venue**: arXiv (cs.CV) | **Citations**: 14\n"
                "- **Authors**: Jingyuan Qi, Zhiyang Xu, Qifan Wang, Lifu Huang\n"
                "- **Open-Access PDF**: https://arxiv.org/pdf/2506.06962v3.pdf"
            ),
        },
        {
            "impactScore": 68,
            "sourceDb": "PubMed",
            "matchedQuery": "retrieval augmented generation clinical decision support",
            "externalId": "PMID:39841205",
            "title": "Evidence-Grounded Biomedical Retrieval-Augmented Generation Reduces Clinical Hallucinations",
            "authors": ["Elena Rostova", "Marcus Chen", "David Alvarez"],
            "publishedDate": "2025-11-14",
            "publicationYear": 2025,
            "venue": "Nature Medicine",
            "doi": "10.1038/s41591-025-03412-x",
            "citationCount": 53,
            "pdfUrl": "https://doi.org/10.1038/s41591-025-03412-x",
            "paperUrl": "https://pubmed.ncbi.nlm.nih.gov/39841205/",
            "abstract": (
                "Multi-source biomedical RAG combining PubMed abstracts, OpenAlex citation graphs, and clinical guidelines "
                "improves factual precision by 31.4% across 1,200 multi-hop diagnostic QA benchmarks."
            ),
            "subjects": ["Biomedical NLP", "Clinical AI"],
            "chunkId": "paper-98b2c4e118a0441d",
            "mcpResourceUri": "paper://pubmed/39841205",
            "estimatedTokens": 365,
            "bibtex": (
                "@article{rostova2025_98b2c,\n"
                "  title = {Evidence-Grounded Biomedical Retrieval-Augmented Generation Reduces Clinical Hallucinations},\n"
                "  author = {Elena Rostova and Marcus Chen and David Alvarez},\n"
                "  year = {2025},\n"
                "  journal = {Nature Medicine},\n"
                "  doi = {10.1038/s41591-025-03412-x}\n}"
            ),
            "markdownRagChunk": (
                "### Evidence-Grounded Biomedical Retrieval-Augmented Generation Reduces Clinical Hallucinations (2025)\n"
                "- **Source**: PubMed | **Venue**: Nature Medicine | **Citations**: 53\n"
                "- **DOI**: `10.1038/s41591-025-03412-x`"
            ),
        },
    ],
}



import datetime as _dt
import hashlib as _hashlib
import html as _html
import re as _re
import xml.etree.ElementTree as _ET

_SEC_TICKER_CACHE: dict[str, dict[str, Any]] | None = None
_SEC_ITEM_RE = _re.compile(
    r"\b(Item\s+(?:1A|1B|1C|1|2\.02|2|3|4|5\.02|5|7A|7|8\.01|8|9A|9\.01|10|15)[\.\:\s\-]+[A-Za-z][^\n\r]{2,90})",
    _re.IGNORECASE,
)


def _sec_user_agent() -> str:
    ua = os.environ.get("SEC_USER_AGENT", "").strip()
    return ua if ua else f"SecEdgarArxivRagMcp/{__version__} (opensource-research@github.com)"


def _http_get_bytes(url: str, headers: dict[str, str], max_bytes: int = 0, timeout: int = 25) -> bytes:
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read(max_bytes) if max_bytes > 0 else resp.read()


def _http_get_json(url: str, headers: dict[str, str], timeout: int = 25) -> Any:
    raw = _http_get_bytes(url, headers=headers, timeout=timeout)
    return json.loads(raw.decode("utf-8", errors="replace"))


def _days_between(d1: str | None, d2: str | None) -> int:
    if not d1 or not d2:
        return 0
    try:
        a = _dt.date.fromisoformat(str(d1)[:10])
        b = _dt.date.fromisoformat(str(d2)[:10])
        return abs((b - a).days)
    except Exception:
        return 0


def _shift_year(date_str: str, delta_years: int) -> str | None:
    try:
        d = _dt.date.fromisoformat(date_str[:10])
        return d.replace(year=d.year + delta_years).isoformat()
    except Exception:
        return None


def _pick_latest_usd_fact(us_gaap: dict[str, Any], concepts: list[str], unit_key: str = "USD") -> tuple[float | None, float | None]:
    best_entries: list[dict[str, Any]] = []
    for concept in concepts:
        node = us_gaap.get(concept)
        if not isinstance(node, dict):
            continue
        units = node.get("units") or {}
        arr = units.get(unit_key) or []
        if not arr and unit_key == "USD/shares":
            for k, v in units.items():
                if "shares" in k.lower() and isinstance(v, list) and v:
                    arr = v
                    break
        valid = [
            r for r in arr
            if isinstance(r.get("val"), (int, float))
            and r.get("end")
            and str(r.get("form", "")) in ("10-K", "10-Q", "20-F", "40-F")
        ]
        if valid:
            valid.sort(key=lambda x: (str(x.get("end", "")), str(x.get("filed", ""))), reverse=True)
            if not best_entries or str(valid[0].get("end", "")) > str(best_entries[0].get("end", "")):
                best_entries = valid
    if not best_entries:
        return None, None
    annuals = [
        r for r in best_entries
        if r.get("form") in ("10-K", "20-F")
        or str(r.get("fp", "")).upper() == "FY"
        or (r.get("start") and r.get("end") and _days_between(r.get("start"), r.get("end")) >= 330)
    ]
    pool = annuals if annuals and str(annuals[0].get("end", "")) >= "2024-01-01" else best_entries
    latest = pool[0]
    latest_val = float(latest["val"])
    latest_end = str(latest["end"])
    latest_span = _days_between(latest.get("start"), latest_end)
    yoy_pct: float | None = None
    target_prev = _shift_year(latest_end, -1)
    if target_prev:
        for cand in pool[1:]:
            cend = str(cand.get("end", ""))
            cspan = _days_between(cand.get("start"), cend)
            if abs(_days_between(target_prev, cend)) <= 25 and (latest_span == 0 or cspan == 0 or abs(latest_span - cspan) <= 35):
                prev_val = float(cand["val"])
                if abs(prev_val) > 1e-6:
                    yoy_pct = round(((latest_val - prev_val) / abs(prev_val)) * 100.0, 2)
                break
    return latest_val, yoy_pct


def parse_xbrl_companyfacts(facts_json: dict[str, Any]) -> dict[str, Any]:
    us_gaap = (facts_json.get("facts") or {}).get("us-gaap") or {}
    if not us_gaap:
        return {}
    rev, rev_yoy = _pick_latest_usd_fact(
        us_gaap,
        ["RevenueFromContractWithCustomerExcludingAssessedTax", "Revenues", "SalesRevenueNet", "RevenuesNetOfInterestExpense"],
    )
    net_inc, ni_yoy = _pick_latest_usd_fact(us_gaap, ["NetIncomeLoss", "ProfitLoss"])
    op_inc, _ = _pick_latest_usd_fact(us_gaap, ["OperatingIncomeLoss"])
    cash, _ = _pick_latest_usd_fact(
        us_gaap,
        ["CashAndCashEquivalentsAtCarryingValue", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents"],
    )
    assets, _ = _pick_latest_usd_fact(us_gaap, ["Assets"])
    liab, _ = _pick_latest_usd_fact(us_gaap, ["Liabilities"])
    eps, _ = _pick_latest_usd_fact(us_gaap, ["EarningsPerShareDiluted", "EarningsPerShareBasic"], unit_key="USD/shares")
    op_margin = round((op_inc / rev) * 100.0, 2) if (rev and abs(rev) > 0 and op_inc is not None) else None
    return {
        "revenueUsd": round(rev, 2) if rev is not None else None,
        "revenueYoyPct": rev_yoy,
        "netIncomeUsd": round(net_inc, 2) if net_inc is not None else None,
        "netIncomeYoyPct": ni_yoy,
        "operatingIncomeUsd": round(op_inc, 2) if op_inc is not None else None,
        "operatingMarginPct": op_margin,
        "cashAndEquivalentsUsd": round(cash, 2) if cash is not None else None,
        "totalAssetsUsd": round(assets, 2) if assets is not None else None,
        "totalLiabilitiesUsd": round(liab, 2) if liab is not None else None,
        "dilutedEps": round(eps, 4) if eps is not None else None,
    }


def _strip_ixbrl_to_chunks(raw_html: str, max_chunks: int = 4) -> list[tuple[str, str]]:
    cleaned = _re.sub(r"(?is)<(script|style|ix:header|head)[^>]*>.*?</\1>", " ", raw_html)
    cleaned = _re.sub(r"(?i)<br\s*/?>|</p>|</tr>|</div>|</h[1-6]>|</li>", "\n", cleaned)
    cleaned = _re.sub(r"<[^>]+>", " ", cleaned)
    text = _html.unescape(cleaned)
    lines = [_re.sub(r"[ \t]+", " ", ln).strip() for ln in text.splitlines()]
    lines = [ln for ln in lines if len(ln) >= 25]
    joined = "\n".join(lines)
    if not joined:
        return [("Filing Summary", "No readable narrative text extracted from primary filing snippet.")]
    chunks: list[tuple[str, str]] = []
    matches = list(_SEC_ITEM_RE.finditer(joined))
    if matches:
        for idx, m in enumerate(matches):
            sec_title = _re.sub(r"\s+", " ", m.group(1)).strip()[:80]
            start = m.start()
            end = matches[idx + 1].start() if idx + 1 < len(matches) else min(len(joined), start + 2400)
            body = joined[start:min(end, start + 1800)].strip()
            if len(body) >= 120:
                chunks.append((sec_title, body))
            if len(chunks) >= max_chunks:
                break
    if not chunks:
        step = 1500
        for i in range(0, min(len(joined), step * max_chunks), step):
            snippet = joined[i:i + step].strip()
            if snippet:
                chunks.append((f"Filing Excerpt #{len(chunks) + 1}", snippet))
    return chunks[:max_chunks]


def _direct_sec_edgar_extract(
    tickers: list[str],
    forms: list[str],
    max_filings_per_company: int,
    include_xbrl_financials: bool,
    extract_markdown_chunks: bool,
    max_chunks_per_filing: int,
) -> list[dict[str, Any]]:
    global _SEC_TICKER_CACHE
    headers = {"User-Agent": _sec_user_agent(), "Accept": "application/json,text/html,*/*"}
    if _SEC_TICKER_CACHE is None:
        raw_map = _http_get_json("https://www.sec.gov/files/company_tickers.json", headers=headers)
        cache: dict[str, dict[str, Any]] = {}
        for entry in (raw_map.values() if isinstance(raw_map, dict) else raw_map):
            tk = str(entry.get("ticker", "")).strip().upper()
            c_str = str(entry.get("cik_str", "")).strip()
            if c_str.isdigit():
                c10 = c_str.zfill(10)
                rec = {"ticker": tk or c10, "cik10": c10, "cikInt": int(c_str), "title": str(entry.get("title", "")).strip()}
                if tk:
                    cache[tk] = rec
                cache[c10] = rec
                cache[str(int(c_str))] = rec
        _SEC_TICKER_CACHE = cache

    results: list[dict[str, Any]] = []
    wanted_forms = set(forms)
    for tk in tickers:
        key = tk.zfill(10) if tk.isdigit() else tk
        meta = _SEC_TICKER_CACHE.get(key)
        if not meta and tk.isdigit():
            meta = {"ticker": tk, "cik10": tk.zfill(10), "cikInt": int(tk), "title": f"CIK {tk.zfill(10)}"}
        if not meta:
            continue
        cik10 = meta["cik10"]
        cik_int = meta["cikInt"]
        sub = _http_get_json(f"https://data.sec.gov/submissions/CIK{cik10}.json", headers=headers)
        xbrl: dict[str, Any] = {}
        if include_xbrl_financials:
            try:
                facts = _http_get_json(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik10}.json", headers=headers)
                xbrl = parse_xbrl_companyfacts(facts)
            except Exception:
                xbrl = {}

        recent = (sub.get("filings") or {}).get("recent") or {}
        f_forms = recent.get("form") or []
        f_accs = recent.get("accessionNumber") or []
        f_dates = recent.get("filingDate") or []
        f_rep_dates = recent.get("reportDate") or []
        f_docs = recent.get("primaryDocument") or []

        matched = 0
        for idx, frm in enumerate(f_forms):
            frm_up = str(frm).upper()
            if wanted_forms and frm_up not in wanted_forms:
                continue
            acc = str(f_accs[idx]) if idx < len(f_accs) else ""
            fdate = str(f_dates[idx]) if idx < len(f_dates) else ""
            rdate = str(f_rep_dates[idx]) if idx < len(f_rep_dates) else ""
            pdoc = str(f_docs[idx]) if idx < len(f_docs) else ""
            acc_nodash = acc.replace("-", "")
            filing_url = f"https://www.sec.gov/Archives/edgar/data/{cik_int}/{acc_nodash}/{pdoc}" if (acc_nodash and pdoc) else f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={cik10}"

            sec_chunks: list[tuple[str, str]] = [("XBRL Financial Snapshot", f"{meta['title']} ({meta['ticker']}) {frm_up} filed {fdate}.")]
            if extract_markdown_chunks and acc_nodash and pdoc:
                try:
                    raw_bytes = _http_get_bytes(filing_url, headers=headers, max_bytes=450_000)
                    sec_chunks = _strip_ixbrl_to_chunks(raw_bytes.decode("utf-8", errors="replace"), max_chunks=max(1, max_chunks_per_filing))
                except Exception:
                    pass

            for c_idx, (sec_name, chunk_md) in enumerate(sec_chunks, start=1):
                cid = _hashlib.sha1(f"{meta['ticker']}:{acc}:{c_idx}".encode("utf-8")).hexdigest()[:16]
                row: dict[str, Any] = {
                    "ticker": meta["ticker"],
                    "cik": cik10,
                    "companyName": sub.get("name") or meta["title"],
                    "exchange": (sub.get("exchanges") or [""])[0] if sub.get("exchanges") else "",
                    "sicCode": sub.get("sic") or "",
                    "sicDescription": sub.get("sicDescription") or "",
                    "fiscalYearEnd": sub.get("fiscalYearEnd") or "",
                    "formType": frm_up,
                    "accessionNumber": acc,
                    "filingDate": fdate,
                    "reportDate": rdate,
                    "filingUrl": filing_url,
                    "chunkIndex": c_idx,
                    "chunkId": f"sec-{meta['ticker'].lower()}-{cid}",
                    "mcpResourceUri": f"sec://{meta['ticker']}/{frm_up}/{acc}#chunk-{c_idx}",
                    "secItemSection": sec_name,
                    "estimatedTokens": max(1, len(chunk_md) // 4),
                    "markdownChunk": chunk_md,
                }
                row.update(xbrl)
                results.append(row)
            matched += 1
            if matched >= max_filings_per_company:
                break
    return results


def _direct_search_papers(
    queries: list[str],
    sources: list[str],
    max_papers_per_source: int,
    min_publication_year: int,
) -> list[dict[str, Any]]:
    headers = {"User-Agent": _sec_user_agent(), "Accept": "application/json,application/xml,*/*"}
    out: list[dict[str, Any]] = []
    cap = max(1, min(int(max_papers_per_source), 20))
    for q in queries:
        if "arxiv" in sources:
            try:
                qs = urllib.parse.urlencode({"search_query": f"all:{q}", "start": "0", "max_results": str(cap), "sortBy": "relevance"})
                xml_bytes = _http_get_bytes(f"https://export.arxiv.org/api/query?{qs}", headers=headers)
                root = _ET.fromstring(xml_bytes)
                ns = {"a": "http://www.w3.org/2005/Atom"}
                for entry in root.findall("a:entry", ns):
                    pub = (entry.findtext("a:published", default="", namespaces=ns) or "")[:10]
                    yr = int(pub[:4]) if pub[:4].isdigit() else 0
                    if yr and yr < min_publication_year:
                        continue
                    aid_url = (entry.findtext("a:id", default="", namespaces=ns) or "").strip()
                    aid = aid_url.rsplit("/abs/", 1)[-1] if "/abs/" in aid_url else aid_url
                    title = _re.sub(r"\s+", " ", entry.findtext("a:title", default="", namespaces=ns) or "").strip()
                    summary = _re.sub(r"\s+", " ", entry.findtext("a:summary", default="", namespaces=ns) or "").strip()
                    authors = [(a.findtext("a:name", default="", namespaces=ns) or "").strip() for a in entry.findall("a:author", ns)]
                    cats = [c.attrib.get("term", "") for c in entry.findall("a:category", ns) if c.attrib.get("term")]
                    pdf_url = f"https://arxiv.org/pdf/{aid}.pdf" if aid else aid_url
                    cid = _hashlib.sha1(f"arxiv:{aid}".encode("utf-8")).hexdigest()[:16]
                    first_last = (authors[0].split()[-1].lower() if authors and authors[0].split() else "author")
                    out.append({
                        "impactScore": 25,
                        "sourceDb": "arXiv",
                        "matchedQuery": q,
                        "externalId": aid,
                        "title": title,
                        "authors": authors,
                        "publishedDate": pub,
                        "publicationYear": yr or None,
                        "venue": f"arXiv ({cats[0]})" if cats else "arXiv",
                        "doi": "",
                        "citationCount": 0,
                        "pdfUrl": pdf_url,
                        "paperUrl": aid_url,
                        "abstract": summary,
                        "subjects": cats[:5],
                        "chunkId": f"paper-{cid}",
                        "mcpResourceUri": f"paper://arxiv/{aid}",
                        "estimatedTokens": max(1, (len(title) + len(summary)) // 4),
                        "bibtex": f"@article{{{first_last}{yr}_{cid[:5]},\n  title = {{{title}}},\n  author = {{{' and '.join(authors[:6])}}},\n  year = {{{yr}}},\n  url = {{{aid_url}}}\n}}",
                        "markdownRagChunk": f"### {title} ({yr})\n- **Source**: arXiv | **Authors**: {', '.join(authors[:5])}\n- **PDF**: {pdf_url}\n\n{summary}",
                    })
            except Exception:
                pass

        if "openalex" in sources:
            try:
                qs = urllib.parse.urlencode({
                    "search": q,
                    "filter": f"publication_year:>={min_publication_year}",
                    "per-page": str(cap),
                })
                oa = _http_get_json(f"https://api.openalex.org/works?{qs}", headers=headers)
                for w in (oa.get("results") or [])[:cap]:
                    yr = int(w.get("publication_year") or 0)
                    title = str(w.get("title") or "").strip()
                    inv = w.get("abstract_inverted_index") or {}
                    pos_words: list[tuple[int, str]] = []
                    if isinstance(inv, dict):
                        for word, positions in inv.items():
                            for p in (positions or []):
                                pos_words.append((int(p), word))
                    pos_words.sort(key=lambda x: x[0])
                    abstract = " ".join(wd for _, wd in pos_words)
                    authors = [
                        str(((au.get("author") or {}).get("display_name")) or "").strip()
                        for au in (w.get("authorships") or [])
                        if ((au.get("author") or {}).get("display_name"))
                    ]
                    cites = int(w.get("cited_by_count") or 0)
                    doi = str(w.get("doi") or "").replace("https://doi.org/", "")
                    oa_info = w.get("open_access") or {}
                    pdf_url = str(oa_info.get("oa_url") or w.get("doi") or w.get("id") or "")
                    oid = str(w.get("id") or "").rsplit("/", 1)[-1]
                    cid = _hashlib.sha1(f"openalex:{oid}".encode("utf-8")).hexdigest()[:16]
                    score = min(99, 20 + int(min(79, (cites ** 0.5) * 6)))
                    out.append({
                        "impactScore": score,
                        "sourceDb": "OpenAlex",
                        "matchedQuery": q,
                        "externalId": oid,
                        "title": title,
                        "authors": authors[:10],
                        "publishedDate": str(w.get("publication_date") or ""),
                        "publicationYear": yr or None,
                        "venue": str((((w.get("primary_location") or {}).get("source") or {}).get("display_name")) or "OpenAlex"),
                        "doi": doi,
                        "citationCount": cites,
                        "pdfUrl": pdf_url,
                        "paperUrl": str(w.get("doi") or w.get("id") or ""),
                        "abstract": abstract,
                        "subjects": [],
                        "chunkId": f"paper-{cid}",
                        "mcpResourceUri": f"paper://openalex/{oid}",
                        "estimatedTokens": max(1, (len(title) + len(abstract)) // 4),
                        "bibtex": f"@article{{oa{yr}_{cid[:5]},\n  title = {{{title}}},\n  year = {{{yr}}},\n  doi = {{{doi}}}\n}}",
                        "markdownRagChunk": f"### {title} ({yr})\n- **Source**: OpenAlex | **Citations**: {cites}\n- **Link**: {pdf_url}\n\n{abstract}",
                    })
            except Exception:
                pass

        if "pubmed" in sources:
            try:
                qs = urllib.parse.urlencode({
                    "db": "pubmed",
                    "term": f"{q} AND {min_publication_year}:3000[pdat]",
                    "retmax": str(cap),
                    "retmode": "json",
                })
                es = _http_get_json(f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?{qs}", headers=headers)
                id_list = ((es.get("esearchresult") or {}).get("idlist")) or []
                if id_list:
                    sum_qs = urllib.parse.urlencode({"db": "pubmed", "id": ",".join(id_list), "retmode": "json"})
                    sm = _http_get_json(f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?{sum_qs}", headers=headers)
                    res_map = sm.get("result") or {}
                    for pmid in id_list:
                        item = res_map.get(str(pmid))
                        if not isinstance(item, dict):
                            continue
                        title = str(item.get("title") or "").strip().rstrip(".")
                        pubdate = str(item.get("pubdate") or "")
                        yr_m = _re.search(r"\b(19|20)\d{2}\b", pubdate)
                        yr = int(yr_m.group(0)) if yr_m else min_publication_year
                        authors = [str(a.get("name") or "") for a in (item.get("authors") or []) if a.get("name")]
                        venue = str(item.get("fulljournalname") or item.get("source") or "PubMed")
                        purl = f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"
                        cid = _hashlib.sha1(f"pubmed:{pmid}".encode("utf-8")).hexdigest()[:16]
                        out.append({
                            "impactScore": 30,
                            "sourceDb": "PubMed",
                            "matchedQuery": q,
                            "externalId": f"PMID:{pmid}",
                            "title": title,
                            "authors": authors[:10],
                            "publishedDate": pubdate,
                            "publicationYear": yr,
                            "venue": venue,
                            "doi": "",
                            "citationCount": 0,
                            "pdfUrl": purl,
                            "paperUrl": purl,
                            "abstract": "",
                            "subjects": ["Biomedical"],
                            "chunkId": f"paper-{cid}",
                            "mcpResourceUri": f"paper://pubmed/{pmid}",
                            "estimatedTokens": max(1, len(title) // 4),
                            "bibtex": f"@article{{pmid{pmid},\n  title = {{{title}}},\n  journal = {{{venue}}},\n  year = {{{yr}}},\n  url = {{{purl}}}\n}}",
                            "markdownRagChunk": f"### {title} ({yr})\n- **Source**: PubMed ({venue}) | **URL**: {purl}",
                        })
            except Exception:
                pass
    return out


def _load_demo(filename: str) -> list[dict[str, Any]]:
    path = ROOT / "examples" / filename
    if path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))
    if filename in _EMBEDDED_DEMO_FIXTURES:
        return copy.deepcopy(_EMBEDDED_DEMO_FIXTURES[filename])
    raise FileNotFoundError(f"Demo fixture not found: {filename}")


def call_apify_actor(actor_slug: str, payload: dict[str, Any], token: str | None = None, timeout: int = 180) -> list[dict[str, Any]]:
    api_token = (token or (os.environ.get("APIFY_TOKEN") or os.environ.get("APIFY_API_TOKEN") or "")).strip()
    if not api_token:
        store_link = SEC_STORE_URL if "sec-edgar" in actor_slug else ARXIV_STORE_URL
        raise RuntimeError(
            f"APIFY_TOKEN is not set. Pass demo=true (or --demo) for an instant offline preview, "
            f"try it free in your browser at {store_link}, or copy a free Apify API token "
            f"($5/mo free credits = ~1,500+ runs/mo, no credit card) at https://console.apify.com/settings/integrations"
        )
    qs = urllib.parse.urlencode({"token": api_token, "clean": "true", "format": "json"})
    url = f"https://api.apify.com/v2/acts/{actor_slug}/run-sync-get-dataset-items?{qs}"
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        method="POST",
        headers={"Content-Type": "application/json", "User-Agent": f"sec-edgar-arxiv-rag-mcp/{__version__}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8")
            data = json.loads(raw)
            return data if isinstance(data, list) else [data]
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:400]
        raise RuntimeError(f"Apify API HTTP {exc.code}: {detail}") from exc


def extract_sec_edgar_filings(
    tickers_or_ciks: list[str] | None = None,
    form_types: list[str] | None = None,
    max_filings_per_company: int = 2,
    include_xbrl_financials: bool = True,
    extract_markdown_chunks: bool = True,
    max_chunks_per_filing: int = 4,
    demo: bool = False,
    token: str | None = None,
) -> list[dict[str, Any]]:
    tickers = [t.strip().upper() for t in (tickers_or_ciks or ["NVDA"]) if t and t.strip()][:10]
    forms = [f.strip().upper() for f in (form_types or ["10-K", "10-Q", "8-K"]) if f and f.strip()]
    if demo:
        rows = _load_demo("sec_edgar_sample.json")
        filtered = [r for r in rows if r.get("ticker") in tickers]
        return filtered or rows
    payload = {
        "tickersOrCiks": tickers,
        "formTypes": forms,
        "maxFilingsPerCompany": max(1, min(int(max_filings_per_company), 25)),
        "includeXbrlFinancials": bool(include_xbrl_financials),
        "extractFilingMarkdownChunks": bool(extract_markdown_chunks),
        "maxChunksPerFiling": max(1, min(int(max_chunks_per_filing), 40)),
    }
    if (token or (os.environ.get("APIFY_TOKEN") or os.environ.get("APIFY_API_TOKEN") or "")).strip():
        return call_apify_actor(SEC_EDGAR_ACTOR, payload, token=token)
    return _direct_sec_edgar_extract(
        tickers=tickers,
        forms=forms,
        max_filings_per_company=payload["maxFilingsPerCompany"],
        include_xbrl_financials=payload["includeXbrlFinancials"],
        extract_markdown_chunks=payload["extractFilingMarkdownChunks"],
        max_chunks_per_filing=payload["maxChunksPerFiling"],
    )


def compare_sec_financial_peers(
    tickers_or_ciks: list[str] | None = None,
    form_types: list[str] | None = None,
    demo: bool = False,
    token: str | None = None,
) -> dict[str, Any]:
    tickers = [t.strip().upper() for t in (tickers_or_ciks or ["NVDA", "MSFT"]) if t and t.strip()][:10]
    if demo:
        rows = _load_demo("sec_edgar_sample.json")
    else:
        rows = extract_sec_edgar_filings(
            tickers_or_ciks=tickers,
            form_types=form_types or ["10-K", "10-Q"],
            max_filings_per_company=1,
            include_xbrl_financials=True,
            extract_markdown_chunks=False,
            max_chunks_per_filing=1,
            demo=False,
            token=token,
        )
    seen: dict[str, dict[str, Any]] = {}
    for r in rows:
        tk = str(r.get("ticker") or r.get("cik") or "UNKNOWN")
        if tk not in seen:
            assets = r.get("totalAssetsUsd")
            liab = r.get("totalLiabilitiesUsd")
            liab_ratio = round(100.0 * float(liab) / float(assets), 2) if (assets and liab and float(assets) > 0) else None
            seen[tk] = {
                "ticker": tk,
                "companyName": r.get("companyName"),
                "latestForm": r.get("formType"),
                "filingDate": r.get("filingDate"),
                "revenueUsd": r.get("revenueUsd"),
                "revenueYoyPct": r.get("revenueYoyPct"),
                "operatingMarginPct": r.get("operatingMarginPct"),
                "netIncomeUsd": r.get("netIncomeUsd"),
                "cashAndEquivalentsUsd": r.get("cashAndEquivalentsUsd"),
                "liabilitiesToAssetsPct": liab_ratio,
                "dilutedEps": r.get("dilutedEps"),
                "filingUrl": r.get("filingUrl"),
            }
    peers = list(seen.values())
    result: dict[str, Any] = {"companiesCompared": len(peers), "peers": peers}
    if not (token or (os.environ.get("APIFY_TOKEN") or os.environ.get("APIFY_API_TOKEN") or "")).strip():
        result["oneClickCloudBatchUrl"] = "https://console.apify.com/actors/ponderable_zeitgeist~sec-edgar-financial-filings-ai-rag-extractor/input"
        result["cloudBatchNote"] = (
            "Zero-key direct mode active. For 10+ ticker parallel XBRL + full Item 1A/7 RAG chunk datasets "
            "($5/mo free Apify credit, no card): "
            "https://console.apify.com/actors/ponderable_zeitgeist~sec-edgar-financial-filings-ai-rag-extractor/input"
        )
    return result


def search_arxiv_pubmed_rag(
    queries: list[str] | None = None,
    sources: list[str] | None = None,
    max_papers_per_source: int = 5,
    min_publication_year: int = 2023,
    demo: bool = False,
    token: str | None = None,
) -> list[dict[str, Any]]:
    q_list = [q.strip() for q in (queries or ["retrieval augmented generation benchmark"]) if q and q.strip()][:10]
    src_list = [s.strip().lower() for s in (sources or ["arxiv", "pubmed", "openalex"]) if s and s.strip()]
    if demo:
        return _load_demo("arxiv_pubmed_sample.json")
    payload = {
        "queries": q_list,
        "sources": src_list,
        "maxPapersPerSource": max(1, min(int(max_papers_per_source), 50)),
        "minPublicationYear": max(1990, min(int(min_publication_year), 2030)),
    }
    if (token or (os.environ.get("APIFY_TOKEN") or os.environ.get("APIFY_API_TOKEN") or "")).strip():
        return call_apify_actor(ARXIV_PUBMED_ACTOR, payload, token=token)
    return _direct_search_papers(
        queries=q_list,
        sources=src_list,
        max_papers_per_source=payload["maxPapersPerSource"],
        min_publication_year=payload["minPublicationYear"],
    )


def _fmt_billions(val: Any) -> str:
    if isinstance(val, (int, float)):
        return f"${float(val) / 1e9:,.2f}B"
    return "-"


def render_sec_markdown(items: list[dict[str, Any]]) -> str:
    lines = [
        "### SEC EDGAR XBRL Filings & RAG Chunks",
        "",
        "| Ticker | Form | Filing Date | Revenue | YoY % | Op Margin | Net Income | EPS | Section |",
        "|---|---|---|---:|---:|---:|---:|---:|---|",
    ]
    for it in items[:25]:
        yoy = f"+{it['revenueYoyPct']}%" if isinstance(it.get("revenueYoyPct"), (int, float)) and it["revenueYoyPct"] >= 0 else f"{it.get('revenueYoyPct', '-')}%"
        opm = f"{it.get('operatingMarginPct', '-')}%" if it.get("operatingMarginPct") is not None else "-"
        sec = str(it.get("secItemSection") or "-")[:42].replace("|", "/")
        lines.append(
            f"| **{it.get('ticker', '-')}** | `{it.get('formType', '-')}` | {it.get('filingDate', '-')} | "
            f"{_fmt_billions(it.get('revenueUsd'))} | {yoy} | {opm} | {_fmt_billions(it.get('netIncomeUsd'))} | "
            f"{it.get('dilutedEps', '-')} | {sec} |"
        )
    return "\n".join(lines)


def render_peers_markdown(report: dict[str, Any]) -> str:
    lines = [
        "### Multi-Ticker US-GAAP XBRL Peer Benchmark",
        "",
        "| Ticker | Company | Form | Revenue | Rev YoY | Op Margin | Net Income | Cash | Liab/Assets | Diluted EPS |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for p in report.get("peers") or []:
        yoy = f"{p.get('revenueYoyPct')}%" if p.get("revenueYoyPct") is not None else "-"
        opm = f"{p.get('operatingMarginPct')}%" if p.get("operatingMarginPct") is not None else "-"
        lta = f"{p.get('liabilitiesToAssetsPct')}%" if p.get("liabilitiesToAssetsPct") is not None else "-"
        lines.append(
            f"| **{p.get('ticker', '-')}** | {str(p.get('companyName') or '-')[:24]} | `{p.get('latestForm', '-')}` | "
            f"{_fmt_billions(p.get('revenueUsd'))} | {yoy} | {opm} | {_fmt_billions(p.get('netIncomeUsd'))} | "
            f"{_fmt_billions(p.get('cashAndEquivalentsUsd'))} | {lta} | {p.get('dilutedEps', '-')} |"
        )
    if report.get("oneClickCloudBatchUrl"):
        lines.append("")
        lines.append(
            f"*1-Click Multi-Ticker Cloud XBRL + Item 1A/7 RAG Dataset ($5/mo free Apify credit, no card):* {report['oneClickCloudBatchUrl']}"
        )
    return "\n".join(lines)


def render_papers_markdown(items: list[dict[str, Any]]) -> str:
    lines = [
        "### Scientific Literature & Citation RAG Digest (arXiv / PubMed / OpenAlex)",
        "",
        "| Source | Year | Impact | Citations | Title | PDF / Link |",
        "|---|---:|---:|---:|---|---|",
    ]
    for it in items[:25]:
        title = str(it.get("title") or "-")[:64].replace("|", "/")
        link = it.get("pdfUrl") or it.get("paperUrl") or "-"
        lines.append(
            f"| **{it.get('sourceDb', '-')}** | {it.get('publicationYear', '-')} | {it.get('impactScore', '-')} | "
            f"{it.get('citationCount', 0)} | {title} | {link} |"
        )
    return "\n".join(lines)


MCP_TOOLS: list[dict[str, Any]] = [
    {
        "name": "extract_sec_edgar_filings",
        "description": (
            "Extract SEC EDGAR 10-K, 10-Q & 8-K filings, normalized US-GAAP XBRL financials "
            "(Revenue, YoY %, Operating Margin %, Net Income, Cash, Assets, Liabilities, Diluted EPS), "
            "and Item-aware Markdown RAG chunks (Item 1A Risk Factors, Item 7 MD&A) via Apify Actor "
            "ponderable_zeitgeist/sec-edgar-financial-filings-ai-rag-extractor."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "tickers_or_ciks": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "US stock tickers or 10-digit SEC CIKs (e.g. ['NVDA', 'MSFT', 'AAPL'])",
                },
                "form_types": {
                    "type": "array",
                    "items": {"type": "string"},
                    "default": ["10-K", "10-Q", "8-K"],
                },
                "max_filings_per_company": {"type": "integer", "default": 2, "minimum": 1, "maximum": 25},
                "include_xbrl_financials": {"type": "boolean", "default": True},
                "extract_markdown_chunks": {"type": "boolean", "default": True},
                "max_chunks_per_filing": {"type": "integer", "default": 4, "minimum": 1, "maximum": 40},
                "demo": {"type": "boolean", "default": False, "description": "Return bundled verified NVDA/MSFT sample without APIFY_TOKEN"},
            },
            "required": ["tickers_or_ciks"],
        },
    },
    {
        "name": "compare_sec_financial_peers",
        "description": (
            "Benchmark 1 to 10 US public companies side-by-side on normalized US-GAAP XBRL metrics "
            "(Revenue, Revenue YoY %, Operating Margin %, Net Income, Cash, Liabilities/Assets %, Diluted EPS, and latest SEC filing URL)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "tickers_or_ciks": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of 1-10 US tickers or CIKs (e.g. ['NVDA', 'MSFT', 'AMD'])",
                },
                "form_types": {
                    "type": "array",
                    "items": {"type": "string"},
                    "default": ["10-K", "10-Q"],
                },
                "demo": {"type": "boolean", "default": False, "description": "Return bundled verified NVDA vs MSFT benchmark without APIFY_TOKEN"},
            },
            "required": ["tickers_or_ciks"],
        },
    },
    {
        "name": "search_arxiv_pubmed_rag",
        "description": (
            "Search arXiv, PubMed & OpenAlex concurrently for AI/ML, quantitative finance, biotech, and medical papers. "
            "Returns impact score, citation counts, open-access PDF links, BibTeX citations, and vector-ready Markdown RAG chunks "
            "via Apify Actor ponderable_zeitgeist/arxiv-pubmed-research-paper-rag-extractor."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "queries": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Research queries (e.g. ['retrieval augmented generation benchmark', 'financial llm xbrl'])",
                },
                "sources": {
                    "type": "array",
                    "items": {"type": "string"},
                    "default": ["arxiv", "pubmed", "openalex"],
                },
                "max_papers_per_source": {"type": "integer", "default": 5, "minimum": 1, "maximum": 50},
                "min_publication_year": {"type": "integer", "default": 2023, "minimum": 1990, "maximum": 2030},
                "demo": {"type": "boolean", "default": False, "description": "Return bundled verified arXiv/PubMed sample without APIFY_TOKEN"},
            },
            "required": ["queries"],
        },
    },
]


def handle_mcp_request(msg: dict[str, Any]) -> dict[str, Any] | None:
    method = msg.get("method")
    req_id = msg.get("id")
    params = msg.get("params") or {}

    if method == "notifications/initialized" or req_id is None:
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "sec-edgar-arxiv-rag-mcp", "version": __version__},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": MCP_TOOLS}}
    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments") or {}
        try:
            if name == "extract_sec_edgar_filings":
                payload: Any = extract_sec_edgar_filings(
                    tickers_or_ciks=list(args.get("tickers_or_ciks") or ["NVDA"]),
                    form_types=list(args.get("form_types") or ["10-K", "10-Q", "8-K"]),
                    max_filings_per_company=int(args.get("max_filings_per_company", 2)),
                    include_xbrl_financials=bool(args.get("include_xbrl_financials", True)),
                    extract_markdown_chunks=bool(args.get("extract_markdown_chunks", True)),
                    max_chunks_per_filing=int(args.get("max_chunks_per_filing", 4)),
                    demo=bool(args.get("demo", False)),
                )
            elif name == "compare_sec_financial_peers":
                payload = compare_sec_financial_peers(
                    tickers_or_ciks=list(args.get("tickers_or_ciks") or ["NVDA", "MSFT"]),
                    form_types=list(args.get("form_types") or ["10-K", "10-Q"]),
                    demo=bool(args.get("demo", False)),
                )
            elif name == "search_arxiv_pubmed_rag":
                payload = search_arxiv_pubmed_rag(
                    queries=list(args.get("queries") or ["retrieval augmented generation benchmark"]),
                    sources=list(args.get("sources") or ["arxiv", "pubmed", "openalex"]),
                    max_papers_per_source=int(args.get("max_papers_per_source", 5)),
                    min_publication_year=int(args.get("min_publication_year", 2023)),
                    demo=bool(args.get("demo", False)),
                )
            else:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {"code": -32601, "message": f"Unknown tool: {name}"},
                }
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(payload, indent=2, ensure_ascii=False)}],
                    "isError": False,
                },
            }
        except Exception as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": f"Error: {exc}"}],
                    "isError": True,
                },
            }
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def run_mcp_stdio() -> int:
    nl = chr(10)
    for line in sys.stdin:
        raw = line.strip()
        if not raw:
            continue
        try:
            msg = json.loads(raw)
        except json.JSONDecodeError:
            continue
        resp = handle_mcp_request(msg)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + nl)
            sys.stdout.flush()
    return 0


def _write_step_summary(md: str) -> None:
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY", "").strip()
    if summary_path:
        with open(summary_path, "a", encoding="utf-8") as fh:
            fh.write(md + "\n\n")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="sec-edgar-arxiv-rag-mcp",
        description="Zero-dependency CLI, GitHub Action & MCP Server for SEC EDGAR XBRL Filings RAG and arXiv/PubMed/OpenAlex Literature RAG.",
    )
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = p.add_subparsers(dest="cmd")

    sp_sec = sub.add_parser("sec", help="Extract SEC EDGAR 10-K/10-Q/8-K XBRL financials & Markdown RAG chunks")
    sp_sec.add_argument("tickers", nargs="*", default=["NVDA"], help="1-10 US stock tickers or CIKs")
    sp_sec.add_argument("--forms", nargs="+", default=["10-K", "10-Q", "8-K"], help="SEC form types")
    sp_sec.add_argument("--max-filings", type=int, default=2, help="Max recent filings per company (1-25)")
    sp_sec.add_argument("--max-chunks", type=int, default=4, help="Max RAG chunks per filing (1-40)")
    sp_sec.add_argument("--format", choices=("json", "markdown"), default="json", help="Output format")
    sp_sec.add_argument("--step-summary", action="store_true", help="Append Markdown report to GITHUB_STEP_SUMMARY")
    sp_sec.add_argument("--demo", action="store_true", help="Run instant offline demo with verified NVDA/MSFT SEC dataset")

    sp_peers = sub.add_parser("peers", help="Compare 1-10 US public companies side-by-side on US-GAAP XBRL financials")
    sp_peers.add_argument("tickers", nargs="*", default=["NVDA", "MSFT"], help="1-10 US stock tickers or CIKs")
    sp_peers.add_argument("--forms", nargs="+", default=["10-K", "10-Q"], help="SEC form types")
    sp_peers.add_argument("--format", choices=("json", "markdown"), default="json", help="Output format")
    sp_peers.add_argument("--step-summary", action="store_true", help="Append Markdown report to GITHUB_STEP_SUMMARY")
    sp_peers.add_argument("--demo", action="store_true", help="Run instant offline demo with verified NVDA vs MSFT benchmark")

    sp_pap = sub.add_parser("papers", help="Search arXiv, PubMed & OpenAlex for papers, BibTeX & RAG chunks")
    sp_pap.add_argument("queries", nargs="*", default=["retrieval augmented generation benchmark"], help="Research search queries")
    sp_pap.add_argument("--sources", nargs="+", default=["arxiv", "pubmed", "openalex"], help="Databases to search")
    sp_pap.add_argument("--max-papers", type=int, default=5, help="Max papers per query & source (1-50)")
    sp_pap.add_argument("--min-year", type=int, default=2023, help="Minimum publication year")
    sp_pap.add_argument("--format", choices=("json", "markdown"), default="json", help="Output format")
    sp_pap.add_argument("--step-summary", action="store_true", help="Append Markdown report to GITHUB_STEP_SUMMARY")
    sp_pap.add_argument("--demo", action="store_true", help="Run instant offline demo with verified arXiv/PubMed dataset")

    sub.add_parser("mcp", help="Start stdio Model Context Protocol (MCP) JSON-RPC 2.0 server")
    return p


def main(argv: list[str] | None = None) -> int:
    args_in = sys.argv[1:] if argv is None else argv
    if not args_in:
        return run_mcp_stdio()
    args = build_parser().parse_args(args_in)
    if args.cmd == "mcp":
        return run_mcp_stdio()
    if args.cmd == "sec":
        items = extract_sec_edgar_filings(
            tickers_or_ciks=args.tickers,
            form_types=args.forms,
            max_filings_per_company=args.max_filings,
            max_chunks_per_filing=args.max_chunks,
            demo=args.demo,
        )
        md = render_sec_markdown(items)
        if args.step_summary:
            _write_step_summary(md)
        print(md if args.format == "markdown" else json.dumps(items, indent=2, ensure_ascii=False))
        if args.demo:
            print(
                f"[Demo Mode] Live cloud Actor: {SEC_STORE_URL} — Set APIFY_TOKEN (free $5/mo tier = ~1,500+ runs) and omit --demo to query any live US public company.",
                file=sys.stderr,
            )
        return 0
    if args.cmd == "peers":
        report = compare_sec_financial_peers(
            tickers_or_ciks=args.tickers,
            form_types=args.forms,
            demo=args.demo,
        )
        md = render_peers_markdown(report)
        if args.step_summary:
            _write_step_summary(md)
        print(md if args.format == "markdown" else json.dumps(report, indent=2, ensure_ascii=False))
        if args.demo:
            print(
                f"[Demo Mode] Live cloud Actor: {SEC_STORE_URL} — Set APIFY_TOKEN (free $5/mo tier = ~1,500+ runs) and omit --demo to benchmark any US tickers.",
                file=sys.stderr,
            )
        return 0
    if args.cmd == "papers":
        items = search_arxiv_pubmed_rag(
            queries=args.queries,
            sources=args.sources,
            max_papers_per_source=args.max_papers,
            min_publication_year=args.min_year,
            demo=args.demo,
        )
        md = render_papers_markdown(items)
        if args.step_summary:
            _write_step_summary(md)
        print(md if args.format == "markdown" else json.dumps(items, indent=2, ensure_ascii=False))
        if args.demo:
            print(
                f"[Demo Mode] Live cloud Actor: {ARXIV_STORE_URL} — Set APIFY_TOKEN (free $5/mo tier = ~1,500+ runs) and omit --demo to search live arXiv, PubMed & OpenAlex.",
                file=sys.stderr,
            )
        return 0
    build_parser().print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
