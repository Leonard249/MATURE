# base OS
FROM python:3.13-slim

# Download uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/

# app location
WORKDIR /app

# library dependencies
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project --no-dev

# Copy packages from within src only
COPY src ./src
ENV PATH="/app/.venv/bin:$PATH"

# expose port + call
EXPOSE 8000

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]