# Financial RAG Chatbot

A RAG pipeline that ingests SEC EDGAR filings (10-K, 10-Q, etc.) and lets you ask natural language questions about them.

## Stack

- **LangChain** — orchestration & RAG chain
- **Chroma** — vector database (local, persistent)
- **OpenAI** — embeddings (`text-embedding-3-small`) + chat (`gpt-4o-mini`)

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env and add your OpenAI API key
```

## Usage

### 1. Ingest filings from SEC EDGAR

```bash
# Fetch and ingest Apple 10-K filings
python ingest.py "Apple Inc" --filing-type 10-K --max-results 2

# Fetch Microsoft filings
python ingest.py "Microsoft Corp" --filing-type 10-K
```

### 2. (Optional) Ingest local files

Place `.txt` or `.html` filing documents in a folder, then:

```python
from ingestion.local_loader import load_local_files
from ingestion.processor import create_documents
from vectorstore import add_documents

raw = load_local_files("./my_filings")
chunks = create_documents(raw)
add_documents(chunks)
```

### 3. Chat

```bash
python chat.py
```

Example questions:
- "What were Apple's risk factors in 2024?"
- "Summarize Microsoft's revenue breakdown"
- "What did the company say about AI investments?"

## Project Structure

```
├── config.py              # Configuration & env vars
├── ingest.py              # CLI to ingest filings from EDGAR
├── chat.py                # Interactive chatbot CLI
├── rag_chain.py           # LangChain RAG chain
├── vectorstore.py         # Chroma vector store management
├── ingestion/
│   ├── edgar_fetcher.py   # SEC EDGAR API client
│   ├── local_loader.py    # Load local .txt/.html files
│   └── processor.py       # Text splitting into chunks
├── requirements.txt
└── .env.example
```

## Notes

- SEC EDGAR requires a `User-Agent` header — update `USER_AGENT` in `config.py` with your info.
- EDGAR rate limits apply (~10 req/sec). The fetcher includes a small delay.
- Chroma persists to `./chroma_db/` so you don't need to re-ingest between sessions.
