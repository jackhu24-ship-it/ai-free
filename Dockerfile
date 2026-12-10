# Five-Agent AI OS Production Container
FROM python:3.12-slim

ENV VERSION=1.0.3 \
    PYTHONUTF8=1 \
    ZERO_DESKTOP=true \
    NODE_ENV=production

WORKDIR /app
COPY . /app

RUN pip install --no-cache-dir -e .

EXPOSE 9200 9201 9202 9203
CMD ["python", "src/deep_space_quantum_swarm_core.py"]
