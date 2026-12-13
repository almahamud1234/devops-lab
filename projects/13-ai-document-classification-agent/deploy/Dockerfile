FROM python:3.12-slim
WORKDIR /app
RUN useradd -u 10001 -m agentuser
COPY agent/ /app/agent/
USER 10001
EXPOSE 8090
CMD ["python3", "/app/agent/server.py"]
