FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml README.md LICENSE ./
COPY src ./src
RUN python -m pip install --no-cache-dir '.[web]'
USER 65532:65532
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "arab_eval_guard.web:app", "--host", "0.0.0.0", "--port", "8000"]
