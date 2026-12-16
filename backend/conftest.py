import os

# The application requires SECRET_KEY and no longer ships a fallback.
# Tests set one before importing app.config.
os.environ.setdefault("SECRET_KEY", "test-secret-not-for-production")
