FROM node:22.12.0-bookworm-slim AS frontend-build

WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim-bookworm AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DJANGO_SETTINGS_MODULE=aastha_cms.settings.quality \
    AASTHA_EDITORIAL_V37=1 \
    SECRET_KEY=quality-gate-only-not-for-production \
    PORT=8000

WORKDIR /app

RUN apt-get update \
    && apt-get install --no-install-recommends -y \
        build-essential \
        libpq-dev \
        libxml2-dev \
        libxslt1-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt ./
RUN python -m pip install --no-cache-dir --requirement requirements.txt

COPY . ./
COPY --from=frontend-build /app/home/static/ui ./home/static/ui

RUN python tools/build_studio_v4_renditions.py --release \
    && python tools/generate_responsive_clinical_images.py \
    && python manage.py collectstatic --no-input

EXPOSE 8000

CMD ["sh", "-c", "python manage.py migrate --noinput && gunicorn aastha_cms.wsgi:application --bind 0.0.0.0:${PORT}"]
