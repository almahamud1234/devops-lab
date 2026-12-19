FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src

RUN addgroup --system appgroup && adduser --system --ingroup appgroup appuser

WORKDIR /app

COPY config/ /app/config/
COPY src/ /app/src/

RUN chown -R appuser:appgroup /app

USER appuser

EXPOSE 8080

CMD ["python3", "src/server.py"]
