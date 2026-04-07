"""Interactive financial RAG chatbot.

Usage:
    python chat.py
"""

from rag_chain import ask


def main():
    print("=" * 60)
    print("  Financial RAG Chatbot")
    print("  Ask questions about ingested SEC filings.")
    print("  Type 'quit' or 'exit' to stop.")
    print("=" * 60)

    while True:
        try:
            question = input("\n📊 You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not question:
            continue
        if question.lower() in ("quit", "exit", "q"):
            print("Goodbye!")
            break

        print("\n🔍 Searching filings...\n")
        try:
            answer = ask(question)
            print(f"🤖 Assistant: {answer}")
        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    main()
