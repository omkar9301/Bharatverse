"""
BharatVerse — run.py
Flask development server entry point.

Usage:
    python run.py                       # development (debug on)
    python run.py --env production      # production mode
    flask run --host=0.0.0.0 --port=5000
"""

import os
import argparse
from app import create_app

parser = argparse.ArgumentParser()
parser.add_argument("--env",  default="development",
                    choices=["development","production","testing"])
parser.add_argument("--port", default=5000, type=int)
parser.add_argument("--host", default="127.0.0.1")
args, _ = parser.parse_known_args()

app = create_app(args.env)

if __name__ == "__main__":
    print(f"\n🚀 BharatVerse starting on http://{args.host}:{args.port}")
    print(f"   Environment : {args.env}")
    print(f"   Debug       : {app.config['DEBUG']}\n")
    app.run(host=args.host, port=args.port,
            debug=app.config["DEBUG"], use_reloader=False)
