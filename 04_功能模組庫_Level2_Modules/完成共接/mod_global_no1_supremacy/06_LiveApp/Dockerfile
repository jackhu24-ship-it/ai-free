# Vultr 部署通用骨架（尚未在 Vultr 實際驗證）
FROM python:3.12-slim
RUN useradd --create-home --uid 10001 agent
WORKDIR /app
COPY 02_SourceCode/ ./02_SourceCode/
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
USER agent
# TODO: 題冊公布後補入口指令與埠
CMD ["python", "-c", "print('PHANToM Grid sandbox skeleton ready')"]
