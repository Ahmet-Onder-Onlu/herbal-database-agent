# Herbal Supplement Database Agent

A Turkish question-answering agent that combines Google Gemini with a relational database of herbal supplements. It extracts keywords from a question, searches the database and generates an answer from the matching records.

```mermaid
flowchart LR
    Q[Question] --> K[Keyword extraction: Gemini]
    K --> D[(PostgreSQL / MySQL)]
    D --> C[Context]
    C --> R[Answer generation: Gemini]
```

The code follows a modular agent design inspired by the Model Context Protocol (MCP). It does not implement an MCP server or client.

## Getting started

Requires Python 3.8+, PostgreSQL or MySQL, and a Google AI Studio API key.

```bash
python -m venv venv
source venv/bin/activate         # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Create the table (PostgreSQL syntax) and import your data:

```sql
CREATE TABLE bitkisel_takviyeler (
    id SERIAL PRIMARY KEY,
    "Bitki Adı" VARCHAR(255),
    "Latince Adı" VARCHAR(255),
    "Etken Madde" TEXT,
    "Farmakolojik Etki" TEXT,
    "Ürün Adı" VARCHAR(255),
    "Firma" VARCHAR(255)
);
```

Create a `.env` file:

```env
GOOGLE_API_KEY=your_api_key
DB_ENGINE=postgres
DB_HOST=localhost
DB_PORT=5432
DB_NAME=drugdb
DB_USER=postgres
DB_PASSWORD=your_password
```

`DB_ENGINE` accepts `postgres` or `mysql` and defaults to `mysql`.

## Usage

```bash
python main.py                                            # interactive mode
python main.py "Sarımsak ve kekiğin faydaları nedir?"     # single question
python main.py --api "bağışıklık güçlendiren bitkiler"    # API mode
```

Optional settings: `MAX_RESULTS` (default 10), `TEMPERATURE` (default 0.7) and `APP_DEBUG`.

## Project structure

```
agents/      keyword extraction, database search and answer generation
config/      environment settings
database/    connection and queries
prompts/     prompt templates
utils/       logging and validation helpers
main.py      command-line entry point
```

Answers are for information only and are not medical advice.
