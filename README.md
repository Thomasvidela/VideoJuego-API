# 🎮 Video Game Recommender API

A RESTful API for managing personal video game libraries, with Wikidata integration for game metadata and token-based authentication. Built with Flask and documented via OpenAPI/Swagger.

> Developed as part of the **Computer Networks & Distributed Systems** course at FaMAF – Universidad Nacional de Córdoba (2026).

---

## ✨ Features

- **User management** — full CRUD: create, read, update, and delete users
- **Personal game lists** — each user maintains their own library with status flags (`owned`, `want`, `played`, `liked`) and an `added_on` date
- **Wikidata integration** — search and retrieve video game metadata (title, genre, platform, description) via the Wikidata public API
- **Game suggestions** — get a random game recommendation from the user's owned library, optionally filtered by genre
- **Token-based auth** — registration, login with hashed passwords (Werkzeug), and expiring session tokens
- **Swagger UI** — interactive API documentation served at `/docs`
- **Health check** — `/health` endpoint for Docker and load balancer monitoring
- **Test suite** — public and private tests with ≥ 70 % coverage enforced by `pytest-cov`
- **Code quality** — linting with Ruff and cyclomatic complexity checks with Radon

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.10+ |
| Framework | Flask 3 |
| Database | SQLite (via Python `sqlite3`) |
| External API | Wikidata REST API |
| Auth | UUID tokens + Werkzeug password hashing |
| API Contract | OpenAPI 3 / Swagger UI |
| Containerization | Docker + Docker Compose |
| Testing | pytest, pytest-cov, requests-mock |
| Linting | Ruff, Radon |

---

## 📁 Project Structure

```
.
├── src/
│   ├── app.py            # Flask entry point — route registration & middleware
│   ├── auth.py           # Registration, login, and token validation handlers
│   ├── auth_common.py    # Shared auth helpers (token extraction, user lookup)
│   ├── filtros.py        # Reusable filtering and sorting logic for game lists
│   ├── juegos.py         # Personal game list endpoints (add, update, delete)
│   ├── store.py          # SQLite persistence layer (users, catalog, lists)
│   ├── sugerencias.py    # Random game suggestion endpoint
│   ├── usuarios.py       # User CRUD endpoints
│   └── wikidata.py       # Wikidata API client and entity mapping
├── tests/
│   ├── conftest.py
│   ├── test_metrics.py           # Style and complexity checks
│   ├── test_public/              # Public endpoint tests
│   └── test_private/             # Edge case and integration tests
├── openapi.yaml          # Full API contract (OpenAPI 3)
├── Dockerfile
├── docker-compose.yml
├── Makefile
├── pyproject.toml
├── requirements.txt
└── .env.example
```

---

## 🚀 Getting Started

### Option A — Docker (recommended)

```bash
cp .env.example .env
docker compose up --build
```

The API will be available at **http://localhost:5000**.  
Open **http://localhost:5000/docs** for the interactive Swagger UI.

### Option B — Local virtualenv

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
make run                         # or: PYTHONPATH=. python3 -m src.app
```

---

## ⚙️ Environment Variables

Copy `.env.example` to `.env` and adjust as needed:

```env
# Optional: identifies your requests to the Wikidata API
WIKIDATA_USER_AGENT=MyApp/1.0

# Optional: enable Flask auto-reload during development
FLASK_DEBUG=1
```

The SQLite database is created automatically at `instance/datos.db` on first run. To reset it:

```bash
make clean-db
```

---

## 🔌 API Overview

All endpoints are fully described in `openapi.yaml` and browsable via `/docs`.

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/auth/registro` | Register a new user |
| `POST` | `/auth/login` | Login and receive a session token |
| `GET` | `/usuarios` | List all users |
| `POST` | `/usuarios` | Create a user |
| `GET` | `/usuarios/{id}` | Get a user by ID |
| `PUT` | `/usuarios/{id}` | Update a user *(requires auth)* |
| `DELETE` | `/usuarios/{id}` | Delete a user *(requires auth)* |
| `GET` | `/usuarios/{id}/juegos` | Get a user's game list |
| `POST` | `/usuarios/{id}/juegos` | Add a game to the list *(requires auth)* |
| `PUT` | `/usuarios/{id}/juegos/{juego_id}` | Update game status *(requires auth)* |
| `DELETE` | `/usuarios/{id}/juegos/{juego_id}` | Remove a game *(requires auth)* |
| `GET` | `/usuarios/{id}/sugerencia` | Get a random game suggestion |
| `GET` | `/juegos` | Search the game catalog (Wikidata) |
| `GET` | `/juegos/{id}` | Get a game by Wikidata Q-id |
| `GET` | `/health` | Health check |

### Authentication

Authenticated endpoints require an `Authorization` header:

```
Authorization: Token <your_token>
```

Tokens are obtained via `/auth/login` and expire after **60 minutes**.

### Quick example with curl

```bash
# Register
curl -X POST http://localhost:5000/auth/registro \
  -H "Content-Type: application/json" \
  -d '{"username": "alice", "nombre": "Alice", "password": "secret123"}'

# Login → get token
curl -X POST http://localhost:5000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "alice", "password": "secret123"}'
# → {"token": "c8714c75..."}

# Use the token to update your profile
curl -X PUT http://localhost:5000/usuarios/1 \
  -H "Authorization: Token c8714c75..." \
  -H "Content-Type: application/json" \
  -d '{"nombre": "Alice Updated"}'

# Search for games on Wikidata
curl "http://localhost:5000/juegos?q=zelda"
```

---

## 🧪 Testing

```bash
make test        # Run the test suite
make grade       # Tests + coverage + lint + complexity (full CI pipeline)
make lint        # Ruff linting + Radon complexity check only
```

With Docker:

```bash
make docker-grade
```

Coverage is enforced at **≥ 70 %**. Cyclomatic complexity is checked by `test_metrics.py` — functions with excessive branching will fail the suite.

---

## 🏗️ Architecture & Design Decisions

### Modular structure
Responsibilities are separated into focused modules (`auth`, `usuarios`, `juegos`, `wikidata`, `store`), allowing parallel development with minimal merge conflicts. Shared logic (auth helpers, filtering) lives in `auth_common.py` and `filtros.py` to avoid duplication.

### Persistence
SQLite is used for simplicity and portability. The main tables (`USUARIOS`, `CATALOGO_JUEGOS`, `LISTAS_JUEGOS`) are loaded into memory at startup for fast reads; every write is immediately persisted via `_persist_*` functions, keeping the business logic clean.

### Security
Passwords are stored as hashes using `werkzeug.security.generate_password_hash`. Session tokens are `uuid4` strings with a configurable TTL (default 60 min) stored as ISO-formatted UTC datetimes.

### Wikidata integration
A custom HTTP client handles search and entity lookup against the Wikidata API. Results are filtered for video games (`P31=Q7889`), mapped to a common schema, and cached in the local catalog to reduce external calls. Wikidata errors return `502 Bad Gateway` to distinguish API failures from missing resources (`404`).

### API contract
All routes conform strictly to `openapi.yaml`. HTTP status codes follow REST conventions: `200` OK, `201` Created, `400` Bad Request, `404` Not Found, `409` Conflict, `502` Bad Gateway.

---

## 📄 License

This project was developed for academic purposes. Feel free to use it as a reference or starting point for your own projects.
