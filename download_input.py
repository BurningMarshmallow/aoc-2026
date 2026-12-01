"""Download a personal Advent of Code 2026 input."""

import argparse
import getpass
import os
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener


ROOT = Path(__file__).resolve().parent


class NoRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("day", type=int, help="day number (1–25)")
    parser.add_argument("--force", action="store_true", help="replace an existing nonempty input")
    args = parser.parse_args()
    if not 1 <= args.day <= 25:
        parser.error("day must be between 1 and 25")

    day = f"day{args.day:02d}"
    path = ROOT / "inputs" / day / f"{day}.txt"
    if path.exists() and path.stat().st_size and not args.force:
        raise SystemExit(f"{path} already contains data; use --force to replace it")

    session = os.environ.get("AOC_SESSION") or getpass.getpass("Advent of Code session cookie: ")
    session = session.strip()
    if not session or any(char.isspace() or char in ';,' for char in session):
        raise SystemExit("Invalid session cookie")

    request = Request(
        f"https://adventofcode.com/2026/day/{args.day}/input",
        headers={"Cookie": f"session={session}", "User-Agent": "aoc-2026 personal input downloader"},
    )
    try:
        with build_opener(NoRedirects).open(request, timeout=30) as response:
            if response.headers.get_content_type() != "text/plain":
                raise SystemExit("Unexpected response type; check your session and puzzle availability")
            data = response.read()
    except HTTPError as error:
        raise SystemExit(f"Download failed (HTTP {error.code}); check your session and puzzle availability") from None
    except (URLError, TimeoutError, OSError) as error:
        raise SystemExit(f"Download failed: {error.reason if isinstance(error, URLError) else error}") from None
    if not data:
        raise SystemExit("Download returned an empty response; input was not saved")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    print(f"Saved input to {path}")


if __name__ == "__main__":
    main()
