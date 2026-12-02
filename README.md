#  Knowledge Sharing Platform

A full-stack web application where users can ask questions, share solutions, vote on helpful answers, and mark the best ones as accepted solutions.

---

## Key Features

- **Authentication & Security:** User registration and login using JWT (Access & Refresh tokens) with protected API endpoints.
- **Question Management:** Create, edit, and delete your own questions, search by keywords, and navigate via pagination.
- **Answer System:** Post answers to questions, as well as edit and delete your own responses.
- **Voting & Accepted Solutions:**
  - Upvote/like system for questions and answers with database-level protection against duplicate votes.
  - Question authors can mark an answer as **accepted/correct** (highlighted visually with a distinct badge and styling).
- **Sorting:** Filter questions and answers by newest or highest vote count.
- **User Profiles:** View and edit personal details and browse a list of all questions created by the user.

---

## Tech Stack

**Backend:**
- **Python 3.12** & **FastAPI** — Asynchronous web framework for building REST APIs.
- **SQLAlchemy (Async)** — ORM for database interactions.
- **Alembic** — Database migration tool.
- **PostgreSQL** — Relational database.
- **Pydantic v2** — Data validation and settings management.
- **Pytest** & **HTTPX** — Asynchronous integration testing for the API.

**Frontend:**
- **React** & **Vite** — Fast, modern frontend library and build tool.
- **React Router** — Client-side routing.
- **Context API** — Global authentication state management.
- **Axios** — HTTP client for backend API communication.
- **CSS3** — Responsive layouts using Flexbox and Grid.

**Infrastructure:**
- **Docker** & **Docker Compose** — Containerization for the backend, frontend, and database services.

---

## Project Structure

```text
fullstack_question_answer_api/
├── backend/
│   ├── app/
│   │   ├── routers/         # API endpoints (auth, questions, answers, users)
│   │   ├── models.py        # SQLAlchemy models
│   │   ├── schemas.py       # Pydantic validation schemas
│   │   ├── crud.py          # Business logic and database queries
│   │   ├── security.py      # JWT handling and password hashing
│   │   ├── database.py      # PostgreSQL connection setup
│   │   └── main.py          # FastAPI application entry point
│   ├── migrations/          # Alembic migrations
│   ├── tests/               # Pytest automated test suite
│   └── Dockerfile
├── frontend/
│   ├── public/              # Static assets
│   ├── src/
│   │   ├── api/             # Axios configuration and API service functions
│   │   ├── assets/          # Icons and images
│   │   ├── components/      # Reusable UI components
│   │   ├── context/         # React Context (auth state)
│   │   ├── pages/           # Application pages
│   │   ├── styles/          # Component and page CSS stylesheets
│   │   ├── utils/           # Helper utilities
│   │   ├── App.jsx          # Main component and route definitions
│   │   └── main.jsx         # React entry point
│   ├── Dockerfile
│   ├── package.json
│   └── vite.config.js       # Vite configuration
└── docker-compose.yml
```

---

## Quick Start (Docker)

### 1. Clone the repository
```bash
git clone [https://github.com/vispol3/fullstack_question_answer_api.git](https://github.com/vispol3/fullstack_question_answer_api.git)
cd fullstack_question_answer_api
```

### 2. Configure environment variables
Create a `.env` file inside the `backend/` directory based on the following example:

```env
DATABASE_URL=database_url
SECRET_KEY=your_super_secret_key_here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
```

### 3. Build and run the containers
```bash
docker compose up --build -d
```

### 4. Apply database migrations
Once the containers are running, execute the Alembic migrations:
```bash
docker compose exec backend alembic upgrade head
```

The application will now be available at:
- **Frontend:** `http://localhost:5173` *(or the port configured in your `docker-compose.yml`, e.g., `3000`)*
- **Backend API:** `http://localhost:8000`
- **Interactive Swagger UI Docs:** `http://localhost:8000/docs`

---

## Running Tests

To run the automated `pytest` suite inside the running backend container:

```bash
docker compose exec backend env PYTHONPATH=. pytest tests
```