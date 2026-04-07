"""Ingest SEC filings into the vector store.

Usage:
    python ingest.py "Apple Inc" --filing-type 10-K --max-results 2
    python ingest.py "Microsoft Corp" --filing-type 10-K
"""

import argparse
from ingestion.edgar_fetcher import fetch_filings_for_company
from ingestion.processor import create_documents
from vectorstore import add_documents


def main():
    parser = argparse.ArgumentParser(description="Ingest SEC filings")
    parser.add_argument("company", help="Company name (e.g. 'Apple Inc')")
    parser.add_argument(
        "--filing-type", default="10-K", help="Filing type (default: 10-K)"
    )
    parser.add_argument(
        "--max-results", type=int, default=2, help="Max filings to fetch"
    )
    args = parser.parse_args()

    print(f"Fetching {args.filing_type} filings for '{args.company}'...")
    raw_docs = fetch_filings_for_company(
        args.company, args.filing_type, args.max_results
    )

    if not raw_docs:
        print("No filings found. Try a different company name or filing type.")
        return

    print("Processing documents into chunks...")
    chunks = create_documents(raw_docs)

    print("Adding to vector store...")
    add_documents(chunks)
    print("Done! Documents are ready for querying.")


if __name__ == "__main__":
    main()
