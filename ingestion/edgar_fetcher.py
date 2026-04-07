"""Fetch SEC EDGAR filings (10-K, earnings transcripts) for a given company."""

import time
import requests
from bs4 import BeautifulSoup
from config import USER_AGENT

HEADERS = {
    "User-Agent": USER_AGENT,
    "Accept-Encoding": "gzip, deflate",
}


def search_edgar_filings(
    company_name: str, filing_type: str = "10-K", max_results: int = 3
) -> list[dict]:
    """Search SEC EDGAR full-text search API for filings.

    Returns list of dicts with company, form_type, filed_date, url keys.
    """
    url = "https://efts.sec.gov/LATEST/search-index"
    params = {
        "q": f'"{company_name}"',
        "dateRange": "custom",
        "startdt": "2023-01-01",
        "enddt": "2025-12-31",
        "forms": filing_type,
    }
    resp = requests.get(url, params=params, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    data = resp.json()

    results = []
    for hit in data.get("hits", {}).get("hits", [])[:max_results]:
        source = hit.get("_source", {})
        names = source.get("display_names", [company_name])
        results.append({
            "company": names[0] if names else company_name,
            "form_type": source.get("form_type", filing_type),
            "filed_date": source.get("file_date", ""),
            "url": _build_filing_url(source),
        })
    return results


def _build_filing_url(source: dict) -> str:
    """Build the SEC EDGAR filing URL from search result source."""
    accession = source.get("accession_no", "").replace("-", "")
    file_name = source.get("file_name", "")
    cik = source.get("ciks", [""])[0] if source.get("ciks") else ""
    return f"https://www.sec.gov/Archives/edgar/data/{cik}/{accession}/{file_name}"


def fetch_filing_text(filing_url: str) -> str:
    """Download and extract plain text from an SEC filing HTML page."""
    time.sleep(0.2)  # respect SEC rate limits
    resp = requests.get(filing_url, headers=HEADERS, timeout=60)
    resp.raise_for_status()

    soup = BeautifulSoup(resp.content, "lxml")
    # Remove script/style tags
    for tag in soup(["script", "style"]):
        tag.decompose()

    text = soup.get_text(separator="\n", strip=True)
    # Collapse excessive whitespace
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return "\n".join(lines)


def fetch_filings_for_company(
    company_name: str,
    filing_type: str = "10-K",
    max_results: int = 2,
) -> list[dict]:
    """Search and download filings, returning docs with text + metadata."""
    filings = search_edgar_filings(company_name, filing_type, max_results)
    docs = []
    for f in filings:
        try:
            text = fetch_filing_text(f["url"])
            docs.append({
                "text": text,
                "metadata": {
                    "company": f["company"],
                    "form_type": f["form_type"],
                    "filed_date": f["filed_date"],
                    "source_url": f["url"],
                },
            })
            print(f"  ✓ Fetched {f['form_type']} for {f['company']} ({f['filed_date']})")
        except Exception as e:
            print(f"  ✗ Failed to fetch {f['url']}: {e}")
    return docs
