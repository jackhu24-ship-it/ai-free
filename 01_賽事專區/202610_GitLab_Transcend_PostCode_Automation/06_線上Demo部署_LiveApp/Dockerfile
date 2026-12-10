# Dockerfile for GitLab Transcend Live Demo
FROM python:3.11-slim

WORKDIR /app
COPY 02_核心代碼庫_SourceCode/ /app/02_核心代碼庫_SourceCode/
COPY 06_線上Demo部署_LiveApp/app.py /app/app.py

EXPOSE 8080
CMD ["python", "app.py"]
