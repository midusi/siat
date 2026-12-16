"""Issue 9: secrets and the public URL come from the environment.

Application code must not keep a fallback secret or a seed password.
A public URL must not use an internal service hostname.
"""

from pathlib import Path

import pytest

from app.config import read_secret_key, reject_internal_public_url

ROOT = Path(__file__).resolve().parents[3]
APP = Path(__file__).resolve().parents[1]


def test_secret_key_is_required(monkeypatch):
    monkeypatch.delenv("SECRET_KEY", raising=False)
    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        read_secret_key()


def test_public_url_rejects_internal_hostname():
    with pytest.raises(RuntimeError, match="minio"):
        reject_internal_public_url("http://minio:9000", "MINIO_PUBLIC_URL")


def test_public_url_accepts_a_browser_host():
    reject_internal_public_url("http://localhost:9000", "MINIO_PUBLIC_URL")
    reject_internal_public_url(None, "MINIO_PUBLIC_URL")


def test_config_has_no_fallback_secret():
    source = (APP / "config.py").read_text()
    assert "change-this-secret" not in source


def test_seed_does_not_hash_a_literal_password():
    source = (APP / "seeds.py").read_text()
    assert 'pwd.hash("admin")' not in source
    assert "password=admin" not in source


def test_compose_reads_keys_from_the_environment():
    compose = (ROOT / "docker-compose.yaml").read_text()
    assert "MINIO_ENDPOINT_URL: ${MINIO_ENDPOINT_URL:-http://minio:9000}" in compose
    assert "EMAIL_FROM: ${EMAIL_FROM:-no-reply@example.com}" in compose
    assert "AUTH_COOKIE_SECURE: ${AUTH_COOKIE_SECURE:-false}" in compose
    assert "http://frontend:3000" not in compose
