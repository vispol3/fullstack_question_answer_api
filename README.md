# Questions-Answer API 
REST API for Question-Answer application build with FastAPI.

This application allows users to ask questions, provide answers, and participate in a voting system. Ratings are calculated based on likes (+1) and dislikes (-1).

## 🚀 Technologies
- Python 3.12
- FastAPI (Web Framework)
- PostgreSQL (Database)
- Alembic (Database migrations)
- SQLAlchemy 2.0 (Async ORM)
- Pydantic v2 (Data validation)
- JWT (Authentication & Authorization)
- Docker & Docker compose (Containerization)

## 🛠 Set up
To get this project runs locally using Docker

1. Clone repository
```bash
git clone https://github.com/vispol3/question-answer-API.git
cd question-answer-API
```
2. Create a .env file in the root directory and fill it with your credentials (use .env.example as a template).

3. Build and run containers:
```bash
docker compose up --build
```

4. Apply migrations:
The migrations should apply automatically on startup, but you can run them manually if needed:
```bash
docker compose exec app alembic upgrade head
```

5. Access the API
- Swagger UI: http://localhost:8000/docs

## 📡 API Endpoints

**Authorization**
| **Method** | **Endpoint** | **Description** |
| --- | --- | --- |
| POST | /auth/ | Register new user |
| POST | /auth/login/ | Login (receive JWT token) |
| POST | /auth/refresh/ | Refresh access token |
| GET | /auth/get_user_by_id/{user_id} | Get user detail (for admins only) |

**Questions**
| **Method** | **Endpoint** | **Description** | **Access** |
| --- | --- | --- | --- |
| POST | /questions/ | Add new question | Authorized |
| GET | /questions/ | List all questions | Everybody |
| GET | /questions/{question_id}/ | Get question details | Everybody |
| PATCH | /questions/{question_id}/ | Update a question | Owner / admin |
| DELETE | /questions/{question_id}/ | Delete a question | Owner / admin |
| GET | /questions/{tag_name}/ | Filter questions by tag | Everybody |
| POST | /questions/{question_id}/vote/ | Like or dislike question | Authorized |

**Answers**
| **Method** | **Endpoint** | **Description** | **Access** |
| --- | --- | --- | --- |
| POST | /questions/{question_id}/answer/ | Add new answer for question | Authorized |
| GET | /questions/{question_id}/answers/ | Get all answers questions | Everybody |
| PATCH | /questions/{question_id}/answers/{answer_id}/ | Update answer | Owner / admin |
| DELETE | /questions/{question_id}/answers/{answer_id}/ | Delete answer | Owner / admin |
| POST | /questions/{question_id}/answers/{answer_id}/vote/ | Like or dislike answer | Authorized |

**Users**
| **Method** | **Endpoint** | **Description** | **Access** |
| --- | --- | --- | --- |
| GET | /users/me/ | Get current user | Authorized |
| GET | /users/ | Get list of all users | Admin |

# Tests

```bash
python3 -m pytest tests
```

# Alembic migrations

```bash
alembic revision --autogenerate -m "description"

alembic upgrade head
```

# Environment variables

| **Variable name** | **Description** |
| --- | ---|
| DATABASE_URL | Link to PostgreSQL database |
| ACCESS_TOKEN_EXPIRE_MINUTES | Lifetime of short-lived access token (in minutes) |
| REFRESH_TOKEN_EXPIRE_DAYS | Lifetime of long-lived refresh token (in days) |
| SECRET_KEY | Secret string used to sign and verify JWT tokens |
| ALGORITHM | Hashing algorithm used for JWT signature |
