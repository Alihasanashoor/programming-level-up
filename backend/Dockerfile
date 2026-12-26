# Backend image: the FastAPI app and nothing else.
# Build:  docker build -t levelup-backend .
# Run:    docker run --rm -p 8000:8000 --env-file .env levelup-backend
FROM python:3.13-slim

# Print logs straight away and don't write .pyc files.
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

WORKDIR /app

# Install packages first, so Docker reuses this layer when only the code changes.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

# Don't run as root inside the container.
RUN useradd --create-home appuser
USER appuser

EXPOSE 8000

# Docker marks the container "unhealthy" if /api/health stops answering.
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/api/health')"

# 0.0.0.0 so the server is reachable from outside the container. Config comes from --env-file.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]