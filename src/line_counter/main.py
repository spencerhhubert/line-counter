from __future__ import annotations

import argparse
from pathlib import Path

import uvicorn

from line_counter.app import createApp
from line_counter.config import DEFAULT_BRANCH, DEFAULT_HOST, DEFAULT_PORT, DEFAULT_REPO_PATH


def parseArgs() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", default=str(DEFAULT_REPO_PATH))
    parser.add_argument("--branch", default=DEFAULT_BRANCH)
    parser.add_argument("--host", default=DEFAULT_HOST)
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    return parser.parse_args()


def main() -> None:
    args = parseArgs()
    app = createApp(repo_root=Path(args.repo), branch=args.branch)
    uvicorn.run(app, host=args.host, port=args.port)


if __name__ == "__main__":
    main()
