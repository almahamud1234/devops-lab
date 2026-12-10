FROM python:3.12-slim

RUN useradd -m -u 10001 appuser
WORKDIR /app
COPY app.py /app/app.py
RUN chown -R appuser:appuser /app

USER appuser
EXPOSE 8000
CMD ["python3", "/app/app.py"]
