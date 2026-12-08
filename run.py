import sys
import os
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from backend.app import app
from backend.config import Config

if __name__ == '__main__':
    print("Starting PixelTruth - AI Image Detector...")
    print(f"Open http://localhost:{Config.PORT} in your browser")
    app.run(host=Config.HOST, port=Config.PORT, debug=Config.DEBUG, use_reloader=False)
