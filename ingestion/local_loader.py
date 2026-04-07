"""Load local financial documents (text/HTML files)."""

import os
from pathlib import Path
from bs4 import BeautifulSoup


def load_local_files(directory: str) -> list[dict]:
    """Load .txt and .html files from a local directory.

    Place downloaded SEC filings in a folder and point here.
    """
    docs = []
    path = Path(directory)
    if not path.exists():
        print(f"Directory {directory} does not exist.")
        return docs

    for file in sorted(path.iterdir()):
        if file.suffix in (".txt", ".html", ".htm"):
            text = file.read_text(errors="ignore")
            if file.suffix in (".html", ".htm"):
                soup = BeautifulSoup(text, "lxml")
                for tag in soup(["script", "style"]):
                    tag.decompose()
                text = soup.get_text(separator="\n", strip=True)

            docs.append({
                "text": text,
                "metadata": {
                    "company": "Unknown",
                    "form_type": "Unknown",
                    "filed_date": "Unknown",
                    "source_url": str(file.absolute()),
                },
            })
            print(f"  ✓ Loaded {file.name} ({len(text)} chars)")
    return docs
