FROM python:3.12-slim

ARG APP_DOCKER_AUTHOR
ARG APP_DOCKER_INT_PORT

LABEL author=${APP_DOCKER_AUTHOR}

WORKDIR /app
ENV PYTHONPATH=/app

COPY ./recommendations/requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY ./utils/ ./utils/
COPY ./recommendations/ ./recommendations/

WORKDIR /app/recommendations

EXPOSE ${APP_DOCKER_INT_PORT}

CMD uvicorn recommendation_service:app --port ${APP_DOCKER_INT_PORT} --host 0.0.0.0