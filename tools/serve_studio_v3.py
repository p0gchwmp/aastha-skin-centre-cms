"""Run the CMS-backed Studio Cut only on loopback."""
import os, sys, argparse
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--port',type=int,default=8033)
    args=parser.parse_args()
    os.environ['DJANGO_SETTINGS_MODULE']='tools.studio_v3_review_settings'
    os.environ['AASTHA_EDITORIAL_V37']='1'
    from django.core.wsgi import get_wsgi_application
    from django.conf import settings
    from whitenoise import WhiteNoise
    from wsgiref.simple_server import make_server
    app=WhiteNoise(get_wsgi_application())
    app.add_files(str(settings.STATIC_ROOT),prefix=settings.STATIC_URL)
    app.add_files(str(settings.MEDIA_ROOT),prefix=settings.MEDIA_URL)
    with make_server('127.0.0.1',args.port,app) as server:
        print(f'Studio V3 local review: http://127.0.0.1:{args.port}/',flush=True)
        server.serve_forever()
if __name__=='__main__': main()
