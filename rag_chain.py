"""RAG chain for financial document Q&A."""

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from config import CHAT_MODEL, OPENAI_API_KEY, RETRIEVER_K
from vectorstore import get_retriever

SYSTEM_PROMPT = """You are a financial analyst assistant. Answer questions
about SEC filings, 10-K reports, and earnings transcripts using ONLY the
provided context. If the context doesn't contain enough information to
answer, say so clearly.

Always cite which company and filing date your answer comes from.

Context:
{context}"""

prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_PROMPT),
    ("human", "{question}"),
])


def format_docs(docs) -> str:
    formatted = []
    for doc in docs:
        meta = doc.metadata
        header = f"[{meta.get('company', '?')} | {meta.get('form_type', '?')} | {meta.get('filed_date', '?')}]"
        formatted.append(f"{header}\n{doc.page_content}")
    return "\n\n---\n\n".join(formatted)


def build_chain():
    """Build the RAG chain."""
    retriever = get_retriever(k=RETRIEVER_K)
    llm = ChatOpenAI(model=CHAT_MODEL, api_key=OPENAI_API_KEY, temperature=0)

    chain = (
        {"context": retriever | format_docs, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )
    return chain


def ask(question: str) -> str:
    """Ask a question against the financial documents."""
    chain = build_chain()
    return chain.invoke(question)
