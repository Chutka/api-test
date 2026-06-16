FROM python:3.13-slim

WORKDIR /app

# Install dependencies first for better layer caching.
COPY pyproject.toml ./
RUN pip install --no-cache-dir \
    "fastapi>=0.136.3" \
    "pydantic[email]>=2.13.4" \
    "sqlalchemy>=2.0.36" \
    "strawberry-graphql[fastapi]>=0.316.0" \
    "uvicorn[standard]>=0.49.0"

COPY app ./app

ENV DATABASE_URL="sqlite:////data/app.db"
VOLUME ["/data"]
EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
