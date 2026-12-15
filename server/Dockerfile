FROM python:3.12-slim
WORKDIR /srv/server
COPY pyproject.toml ./
RUN pip install --no-cache-dir fastapi "uvicorn[standard]" sqlalchemy asyncpg alembic pydantic-settings redis "python-jose[cryptography]" argon2-cffi
COPY . .
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
