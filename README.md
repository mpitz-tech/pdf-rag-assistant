# PDF RAG Assistant

Chat with a set of PDF files. Answers are cited to a file and page, and the system refuses when the evidence is weak.

Built with FastAPI and the Mistral API. Search, ranking and chunking are implemented from scratch (no RAG or search libraries, no vector database).

> Work in progress. Full design notes, diagrams and run steps will be added as the pipeline is built.

## Run

```bash
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then add your Mistral API key
uvicorn app.main:app --reload
```
