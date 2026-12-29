#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

if [[ "${AASTHA_STAFF_REVIEW_MODE:-0}" == "1" ]]; then
  if [[ -z "${STAGING_BASIC_AUTH_USER:-}" || -z "${STAGING_BASIC_AUTH_PASSWORD:-}" ]]; then
    echo "ERROR: STAGING_BASIC_AUTH_USER and STAGING_BASIC_AUTH_PASSWORD must be set in staff review mode." >&2
    exit 1
  fi
fi

if [[ "${AASTHA_DISPOSABLE_STAGING_DB:-0}" == "1" && -z "${DATABASE_URL:-}" ]]; then
  DB_TARGET="${AASTHA_DISPOSABLE_DB_PATH:-/tmp/aastha-staff-review.sqlite3}"
  MEDIA_TARGET="${MEDIA_ROOT:-/tmp/aastha-staff-review-media}"
  PREBUILT_DIR="var/staff-review"
  mkdir -p "$(dirname "$DB_TARGET")" "$MEDIA_TARGET"

  if [[ ! -f "$DB_TARGET" ]]; then
    if [[ -f "$PREBUILT_DIR/disposable-staging.sqlite3" ]]; then
      cp "$PREBUILT_DIR/disposable-staging.sqlite3" "$DB_TARGET"
      if [[ -d "$PREBUILT_DIR/media" ]]; then
        cp -R "$PREBUILT_DIR/media/." "$MEDIA_TARGET/"
      fi
      echo "Loaded pre-built sanitised disposable staging DB into $DB_TARGET."
    else
      echo "Building fresh sanitised disposable staging DB at $DB_TARGET..."
      python manage.py prepare_disposable_staging_db
    fi
  fi
fi

exec gunicorn aastha_cms.wsgi:application \
  --bind "0.0.0.0:${PORT:-8000}" \
  --workers "${WEB_CONCURRENCY:-1}" \
  --timeout 120 \
  --max-requests 500 \
  --max-requests-jitter 50
