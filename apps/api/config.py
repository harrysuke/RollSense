"""Local configuration for the API.

Real environment variables always win. A `.env` file sitting next to this
module fills in whatever is missing, so a developer configures Google sign-in
once instead of exporting the same variables in every shell.

The Android client reads its own copy from `apps/android/local.properties`
(`rollsense.google.webClientId`). Both must name the same OAuth client, or the
API rejects the ID token the app sends.
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

ENV_FILE = Path(__file__).resolve().parent / ".env"

# override=False keeps a real environment variable ahead of the file.
load_dotenv(ENV_FILE, override=False)

# Web OAuth client ID from Google Cloud. The Android Credential Manager request
# sends this as its server client id, and the API verifies the audience of the
# returned ID token against the same value.
GOOGLE_CLIENT_ID = os.getenv("ROLLSENSE_GOOGLE_CLIENT_ID", "")

# Secret used to sign the stateless session token. The development default is
# fine locally and must be overridden anywhere real.
AUTH_SECRET = os.getenv("ROLLSENSE_AUTH_SECRET", "rollsense-local-development-secret")
