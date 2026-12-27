import os

import pytest
from alembic import command
from alembic.config import Config
from alembic.migration import MigrationContext
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url


def test_upgrade_test_database(monkeypatch):
    url = os.getenv("TEST_DATABASE_URL")
    if not url:
        pytest.skip("Set TEST_DATABASE_URL to run the PostgreSQL migration test")
    target = make_url(url)
    if target.get_backend_name() != "postgresql" or not (target.database or "").endswith("_test"):
        pytest.fail("Use a dedicated PostgreSQL database with a name ending in _test")

    monkeypatch.setenv("MIGRATION_DATABASE_URL", url)
    command.upgrade(Config("alembic.ini"), "head")
    with create_engine(target).connect() as connection:
        assert MigrationContext.configure(connection).get_current_revision() == "0001_baseline"
