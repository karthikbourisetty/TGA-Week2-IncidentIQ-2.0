"""Load project-local settings while honoring the current shell environment."""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
ENV_FILE = ROOT / ".env"
DATASET = ROOT / "incidentiq-knowledge"
HISTORICAL_CSV = ROOT / "synthetic_production_incidents.csv"


class FeatureError(Exception):
    """A safe, actionable message suitable for the UI and CLI."""


class Unavailable(FeatureError):
    """A service or required configuration is unavailable."""


def value(name, default="", *, env_file=ENV_FILE):
    if name not in os.environ:
        try:
            load_dotenv(env_file, override=False, interpolate=False)
        except (OSError, UnicodeError):
            raise Unavailable("Could not read the project .env file.") from None
    return os.environ.get(name, default).strip()


def required(name):
    result = value(name)
    if not result:
        raise Unavailable(f"Set {name} in the project .env file.")
    return result


def integer(name, default, minimum, maximum):
    try:
        result = int(value(name, str(default)))
        if minimum <= result <= maximum:
            return result
    except ValueError:
        pass
    raise FeatureError(f"Set {name} to an integer from {minimum} to {maximum}.")
