FROM python:3.12-slim

WORKDIR /app

RUN pip install --no-cache-dir pdm

COPY pyproject.toml pdm.lock README.md ./

COPY src/ ./src/

RUN pdm install --prod

EXPOSE 8080

CMD ["pdm", "run", "python3", "-m", "user_backend"]
