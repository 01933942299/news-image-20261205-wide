"""Decode the bundled front page using only the Python standard library."""
import base64
import os
from pathlib import Path


def main():
    source = Path(__file__).resolve().with_name('entry.png.b64')
    configured = os.environ.get('MAKEFUN_OUTPUT_DIR')
    output = Path(configured) if configured else (Path('/output') if Path('/output').exists() else Path.cwd())
    output.mkdir(parents=True, exist_ok=True)
    payload = base64.b64decode(source.read_bytes(), validate=True)
    (output / 'entry.png').write_bytes(payload)


if __name__ == '__main__':
    main()
