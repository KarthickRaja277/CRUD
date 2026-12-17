# Customer Management API (Week 2 - Day 5)

FastAPI, PostgreSQL, SQLAlchemy, Alembic and X-API-Key authentication.

## Setup (Windows PowerShell)
    python -m venv venv
    venv\Scripts\activate
    pip install -e ".[dev]"
    copy .env.example .env

Edit `.env`: set your PostgreSQL password and an API key.
If the password contains `@`, write it as `%40`.

Create the database (pgAdmin or psql): `CREATE DATABASE customer_db;`

    alembic upgrade head
    python -m uvicorn app.main:app --reload --port 8000

Open http://127.0.0.1:8000/docs, click **Authorize** and paste your API key.

## Tests
    pytest

## Check the table (for the screenshot)
    psql -U postgres -d customer_db -c "\d customers"

## Git
    git init -b main
    git add .gitignore README.md
    git commit -m "Initial commit"
    git checkout -b feature/customer-api
    git add .
    git commit -m "Add customer management API"
    git remote add origin <your-repo-url>
    git push -u origin main feature/customer-api
