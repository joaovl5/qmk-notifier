#!/usr/bin/env -S uv run
import mmap
import sys
import time
from pathlib import Path

SHM_PATH = Path("/tmp/qmk_waybar_shm")
SHM_SIZE = 4096

POLL_INTERVAL = 0.1


def main() -> None:
    last_content = ""
    if not SHM_PATH.exists():
        with open(SHM_PATH, "wb") as f:
            _ = f.write(b"\x00" * SHM_SIZE)

    try:
        while True:
            with open(SHM_PATH, "r+b") as f:
                with mmap.mmap(f.fileno(), SHM_SIZE) as mm:
                    mm.seek(0)
                    raw_content = mm.read(SHM_SIZE)
                    content = (
                        raw_content.rstrip(b"\x00")
                        .decode("utf-8", errors="ignore")
                        .strip()
                    )
                    if content and content != last_content:
                        print(content, flush=True)
                        last_content = content
            time.sleep(POLL_INTERVAL)

    except Exception:
        sys.exit(1)
    finally:
        if SHM_PATH.exists():
            SHM_PATH.unlink()


if __name__ == "__main__":
    main()
