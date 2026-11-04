"""Serve the complete workbench on loopback without loading production settings."""
import os,sys,argparse
from pathlib import Path
from wsgiref.simple_server import make_server
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
os.environ['DJANGO_SETTINGS_MODULE']='tools.complete_review_settings'
os.environ['AASTHA_EDITORIAL_V37']='1'
from django.core.wsgi import get_wsgi_application
from django.conf import settings
from whitenoise import WhiteNoise
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--port',type=int,default=8015);args=parser.parse_args()
    app=WhiteNoise(get_wsgi_application())
    app.add_files(str(settings.STATIC_ROOT),prefix=settings.STATIC_URL)
    app.add_files(str(settings.MEDIA_ROOT),prefix=settings.MEDIA_URL)
    with make_server('127.0.0.1',args.port,app) as server:
        print(f'Complete local preview: http://127.0.0.1:{args.port}/',flush=True)
        server.serve_forever()
if __name__=='__main__':main()
