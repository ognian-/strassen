"""Location of pilot JSON records for a standalone invocation."""

import os
from pathlib import Path

R = Path(os.environ.get("PILOT_DATA", "artifacts/campaign45"))
