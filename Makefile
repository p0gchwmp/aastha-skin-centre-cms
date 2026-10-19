PYTHON ?= python3
DJANGO_ENV = DJANGO_SETTINGS_MODULE=aastha_cms.settings.quality AASTHA_EDITORIAL_V37=1 PUBLIC_SITE_URL= SECRET_KEY=quality-gate-only-not-for-production

.PHONY: test frontend-build run

test:
	$(DJANGO_ENV) $(PYTHON) manage.py test home.test_accessibility_contrast home.test_editorial_v37

frontend-build:
	npm --prefix frontend ci --no-audit --no-fund
	npm --prefix frontend run build

run:
	$(PYTHON) manage.py runserver 127.0.0.1:8000
