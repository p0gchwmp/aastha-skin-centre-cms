"""Serve only the isolated CMS review on loopback, with compressed static files."""
import argparse
import os
import sys
from pathlib import Path
from wsgiref.simple_server import make_server

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ["DJANGO_SETTINGS_MODULE"] = "tools.flagship_review_settings"
os.environ["AASTHA_EDITORIAL_V37"] = "1"

from django.conf import settings  # noqa: E402
from django.core.wsgi import get_wsgi_application  # noqa: E402
from whitenoise import WhiteNoise  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8011)
    args = parser.parse_args()
    app = get_wsgi_application()
    # These are disposable public review-media files, never a production mount.
    media = WhiteNoise(app)
    media.add_files(str(settings.STATIC_ROOT), prefix=settings.STATIC_URL)
    media.add_files(str(settings.MEDIA_ROOT), prefix=settings.MEDIA_URL)
    with make_server("127.0.0.1", args.port, media) as server:
        print(f"Local flagship review: http://127.0.0.1:{args.port}/?prototype=flagship", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
