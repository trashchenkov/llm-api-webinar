"""Encode the public materials page as a PNG data URL for the slide export."""
from base64 import b64encode
from io import BytesIO
import sys
from urllib.parse import urlsplit

import segno


if len(sys.argv) != 2:
    raise SystemExit("Usage: python tools/materials_qr.py PUBLIC_MATERIALS_HTTPS_URL")
url = sys.argv[1].strip()
parts = urlsplit(url)
if parts.scheme != "https" or not parts.hostname or parts.username or parts.password:
    raise SystemExit("The materials page must have a public HTTPS URL without credentials.")
image = BytesIO()
segno.make(url, error="m", micro=False).save(image, kind="png", scale=8, border=4)
print("data:image/png;base64," + b64encode(image.getvalue()).decode("ascii"))
