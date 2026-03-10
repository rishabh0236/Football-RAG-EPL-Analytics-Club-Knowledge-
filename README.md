# Football RAG (EPL Analytics + Club Knowledge)

This project builds a football Q&A assistant that combines:
- SQL queries over cleaned English Premier League match data
- Vector search over club background knowledge (Wikipedia-based chunks)

The assistant can answer both:
- Stats questions: rankings, goals, shots, season trends
- Context questions: team history, notable seasons, managers, etc.

## Project Structure

```text
football_rag/
  agent.py
  download_data.py
  data_cleaning.py
  merge_data.py
  build_epl_database.py
  scrape_data.py
  chuncks_teams.py
  build_team_vector_db.py
  tools/
    agent_tools.py
    sql_tool.py
    vector_tool.py
```

## Tech Stack

- Python
- PostgreSQL + SQLAlchemy
- LangChain + Ollama (`mistral`)
- Sentence Transformers (`all-MiniLM-L6-v2`)
- Qdrant (local vector DB)

## Prerequisites

- Python 3.10+ (recommended: 3.11)
- PostgreSQL running locally
- Ollama installed with `mistral` model available
- Internet access for:
  - downloading EPL CSV files
  - fetching Wikipedia pages
  - first-time embedding model download

## Install Dependencies

```bash
pip install pandas sqlalchemy psycopg2-binary requests tqdm wikipedia
pip install langchain langchain-core langchain-ollama langchain-text-splitters
pip install sentence-transformers qdrant-client
```

## Configure Database

DB config is currently hardcoded in:
- `build_epl_database.py`
- `tools/sql_tool.py`
- `test_db.py`

Default values:
- user: `postgres`
- password: `1234`
- host: `localhost`
- port: `5432`
- db: `epl_db`

Update these values to match your local PostgreSQL setup.

## Build Pipeline

Run scripts in this order:

1. Download raw EPL CSVs
```bash
python download_data.py
```

2. Clean each season file
```bash
python data_cleaning.py
```

3. (Optional) Merge raw files into one CSV
```bash
python merge_data.py
```

4. Build PostgreSQL tables and load cleaned matches
```bash
python build_epl_database.py
```

5. Scrape team knowledge documents
```bash
python scrape_data.py
```

6. Split team documents into chunks
```bash
python chuncks_teams.py
```

7. Build local Qdrant vector database
```bash
python build_team_vector_db.py
```

8. Start the assistant
```bash
python agent.py
```

Type `exit` to quit.

## Example Questions

- `Explain Arsenal invincibles`
- `Which team scored the most goals in EPL history?`
- `Compare Liverpool and Manchester City attacking stats`
- `Who conceded fewer goals in season epl_2324?`

## Notes

- The warning about `embeddings.position_ids` while loading `all-MiniLM-L6-v2` is typically safe for this use case.
- If you reset data/vector store, rerun scripts from step 1 or step 5 as needed.
- `vector_db/`, `team_documents.json`, `team_chunks.json`, and generated CSVs are ignored by default in `.gitignore`.

