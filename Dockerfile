FROM python:3.11-slim

LABEL org.opencontainers.image.title="CQA-Godhead"
LABEL org.opencontainers.image.description="CQA-Godhead V4.0 merged autonomous agent runtime"

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt requirements-comm.txt ./
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt -r requirements-comm.txt

COPY . .

RUN useradd -m godhead && chown -R godhead:godhead /app
USER godhead

EXPOSE 8000 8080 8644

HEALTHCHECK --interval=30s --timeout=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8080/api/health')"

CMD ["python", "main.py", "--stack"]
