"""Serve the complete workbench on loopback without loading production settings."""
import os,sys,argparse
from pathlib import Path
from wsgiref.simple_server import make_server
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', type=int)
    parser.add_argument('--richness', action='store_true')
    parser.add_argument('--care', action='store_true')
    args = parser.parse_args()
    port = args.port or (8021 if args.care else 8018 if args.richness else 8015)
    os.environ['DJANGO_SETTINGS_MODULE'] = (
        'tools.care_review_settings' if args.care else
        'tools.richness_review_settings' if args.richness else 'tools.complete_review_settings'
    )
    os.environ['AASTHA_EDITORIAL_V37'] = '1'
    from django.core.wsgi import get_wsgi_application
    from django.conf import settings
    from whitenoise import WhiteNoise
    app=WhiteNoise(get_wsgi_application())
    app.add_files(str(settings.STATIC_ROOT),prefix=settings.STATIC_URL)
    app.add_files(str(settings.MEDIA_ROOT),prefix=settings.MEDIA_URL)
    with make_server('127.0.0.1',port,app) as server:
        print(f'Complete local preview: http://127.0.0.1:{port}/',flush=True)
        server.serve_forever()
if __name__=='__main__':main()
