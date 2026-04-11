FROM python:3.11-slim

LABEL org.opencontainers.image.title="CQA-Godhead"
LABEL org.opencontainers.image.description="Silicon Deity Engine V2.0"
LABEL org.opencontainers.image.source="https://github.com/SultanSah/CQA-Godhead"

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

COPY . .

RUN useradd -m godhead && chown -R godhead:godhead /app
USER godhead

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"

CMD ["python", "main.py", "--gateway"]
