# Multi-stage build for 6G Telemetry Microservice
FROM python:3.12-slim AS builder
WORKDIR /app
COPY src/ /app/src/
RUN pip install --no-cache-dir dataclasses-json

FROM python:3.12-alpine
WORKDIR /app
COPY --from=builder /app/src /app/src
ENV PYTHONUNBUFFERED=1
EXPOSE 9200
ENTRYPOINT ["python", "-m", "src.milestone_107_6g_telemetry"]
