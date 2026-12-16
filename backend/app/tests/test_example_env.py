"""The compose example defines thirteen variables once.

Public URLs are opened by the browser. They must not use an internal
service hostname. Compose keeps the last assignment in the file, so a
later copy replaces the first.
"""

from pathlib import Path
from urllib.parse import urlparse

EXAMPLE_ENV = Path(__file__).resolve().parents[3] / "example.env"

REQUIRED_ONCE = (
    "COMPOSE_PROJECT_NAME",
    "NETWORK_NAME",
    "SECRET_KEY",
    "DB_USER",
    "DB_PASS",
    "DB_NAME",
    "MINIO_ROOT_USER",
    "MINIO_ROOT_PASSWORD",
    "MINIO_BUCKET_NAME",
    "MINIO_PUBLIC_URL",
    "MINIO_URL",
    "BACKEND_URL",
    "ORIGIN",
)

INTERNAL_HOSTS = frozenset(
    {"minio", "backend-api", "backend-worker", "db", "frontend"}
)


def _assignments(path: Path) -> tuple[dict[str, int], dict[str, str]]:
    counts: dict[str, int] = {}
    values: dict[str, str] = {}
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        counts[key] = counts.get(key, 0) + 1
        values[key] = value.strip()
    return counts, values


def _host(url: str) -> str | None:
    return urlparse(url).hostname


def test_thirteen_variables_are_defined_once():
    counts, _ = _assignments(EXAMPLE_ENV)
    repeated = [key for key in REQUIRED_ONCE if counts.get(key, 0) != 1]
    assert repeated == []


def test_public_urls_do_not_use_internal_hostnames():
    _, values = _assignments(EXAMPLE_ENV)

    for key in ("MINIO_PUBLIC_URL", "ORIGIN"):
        assert _host(values[key]) not in INTERNAL_HOSTS

    origins = values["CORS_ALLOWED_ORIGINS"].split(",")
    assert origins
    assert "ORS_ALLOWED_ORIGINS" not in values
    for origin in origins:
        assert _host(origin.strip()) not in INTERNAL_HOSTS


def test_internal_urls_keep_service_hostnames():
    _, values = _assignments(EXAMPLE_ENV)
    assert _host(values["MINIO_URL"]) == "minio"
    assert _host(values["BACKEND_URL"]) == "backend-api"
    assert _host(values["MINIO_ENDPOINT_URL"]) == "minio"
