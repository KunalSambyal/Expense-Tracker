# Full-Stack Asynchronous Expense Tracker

Full-stack expense tracker built with **FastAPI**, **PostgreSQL** with async **SQLAlchemy 2.0**, **Redis**, AI insights by **Ollama LLM**, and **Streamlit** frontend dashboard.

---

## Tech Stack

- **Backend:** FastAPI, SQLAlchemy 2.0 (AsyncIO), PostgreSQL, Alembic, Pydantic V2
- **Caching:** Redis (`redis.asyncio`)
- **Auth:** OAuth2 + JWT (`python-jose`), Argon2 password hashing (`pwdlib`)
- **AI Insight:** Local Ollama (`llama3.2` / `qwen2.5:3b`) with structured JSON output
- **Frontend:** Streamlit, HTTPX, browser cookie persistence (`extra-streamlit-components`)
- **Testing:** Pytest, Pytest-Asyncio, in-memory SQLite (`aiosqlite`)

---

## Key Features

- **Auth & Multi-Tenancy:** JWT authentication with Argon2 hashing, persistent browser cookie sessions across page reloads, and strict per-user data isolation.
- **Expenses & Categories:** Full CRUD for categories and expenses, dynamic filtering (category, amount range, date bounds), sorting, and offset-limit pagination.
- **Analytics & AI Advisor:** SQL aggregations for lifetime/monthly spending and category breakdowns, paired with an on-demand local Ollama advisor that generates budget summaries and saving tips.
- **Redis Caching:** Caches Ollama responses for 30 minutes using a SHA-256 hash of the user's spending summary (`ai_insight:{user_id}:{hash}`). Automatically invalidates whenever expenses change and fails open if Redis is offline.
- **API & Testing:** Consistent `APIResponse[T]` envelope, centralized exception handlers, and 21 async integration tests.

---

## Project Structure

```text
ExpenseTracker/
├── .gitignore
├── README.md
├── backend/
│   ├── alembic.ini
│   ├── main.py
│   ├── pytest.ini
│   ├── requirements.txt
│   ├── app/
│   │   ├── api/v1/endpoints/   # auth, users, categories, expenses
│   │   ├── core/               # config, security, dependencies, exceptions
│   │   ├── db/                 # SQLAlchemy session & Redis client
│   │   ├── models/             # User, Category, Expense ORM models
│   │   ├── schemas/            # Pydantic request/response schemas
│   │   └── services/           # Business logic & Ollama AI service
│   ├── migrations/
│   └── tests/
│       ├── conftest.py
│       ├── test_auth.py
│       ├── test_categories.py
│       └── test_expenses.py
└── frontend/
    ├── .streamlit/config.toml
    ├── api_client.py
    ├── config.py
    ├── main.py
    ├── plan.md
    ├── requirements.txt
```

---

## Getting Started

### Prerequisites

- Python 3.10+
- PostgreSQL
- Redis (or via Docker: `docker run -d --name expensetracker-redis -p 6379:6379 --restart unless-stopped redis:7-alpine`)
- Local Ollama running your chosen model (`ollama run llama3.2`)

---

### Backend Setup

1. **Environment Configuration**:
   Create a `.env` file in the `backend/` directory:

    ```env
    DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/expensetracker
    REDIS_URL=redis://localhost:6379/0
    JWT_KEY=your-secure-random-secret-key
    JWT_ALGORITHM=HS256
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES=60
    PROJECT_NAME="Expense Tracker"
    OLLAMA_HOST=http://localhost:11434
    OLLAMA_MODEL=llama3.2
    ```

2. **Install Backend Dependencies**:

    ```bash
    cd backend
    python -m venv .venv
    source .venv/bin/activate       # On Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    ```

3. **Run Database Migrations**:

    ```bash
    alembic upgrade head
    ```

4. **Start the FastAPI Server**:

    ```bash
    uvicorn main:app --reload
    ```

    Interactive Swagger documentation will be accessible at `http://localhost:8000/docs`.

5. **Run Integration Tests**:
    ```bash
    pytest -v
    ```

---

### Frontend Setup

1. **Install Frontend Dependencies**:
   Open a separate terminal:

    ```bash
    cd frontend
    python -m venv .venv
    source .venv/bin/activate       # On Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    ```

2. **Verify Configuration**:
   Ensure `frontend/config.py` points to your running FastAPI instance:

    ```python
    API_BASE_URL = "http://localhost:8000/api/v1"
    ```

3. **Start the Streamlit Application**:
    ```bash
    streamlit run main.py
    ```
    The application will open automatically in your browser at `http://localhost:8501`.
