FROM python:3.12-slim AS runtime
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 LITELLM_LOCAL_MODEL_COST_MAP=True
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY gateway gateway
COPY alembic.ini .
COPY migrations migrations
RUN chmod -R a+rX gateway migrations alembic.ini
USER 65534:65534
CMD ["uvicorn", "gateway.main:app", "--host", "0.0.0.0", "--port", "8000"]

FROM runtime AS test
USER root
RUN pip install --no-cache-dir pytest==9.2.0 httpx==0.29.0
COPY --from=backend_tests --chmod=755 . /tests
USER 65534:65534
