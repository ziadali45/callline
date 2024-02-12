import shutil

import pytest

from callline.store import Store
from harness import Seeder


@pytest.fixture(scope="session")
def template_db(tmp_path_factory):
    """One migrated database, copied per test instead of re-migrating."""
    path = tmp_path_factory.mktemp("template") / "centre.db"
    Store.open(path).close()
    return path


@pytest.fixture()
def store(template_db, tmp_path):
    path = tmp_path / "centre.db"
    shutil.copy(template_db, path)
    opened = Store.open(path)
    yield opened
    opened.close()


@pytest.fixture()
def seeder(store):
    return Seeder(store)


@pytest.fixture()
def db_path(template_db, tmp_path):
    path = tmp_path / "centre.db"
    shutil.copy(template_db, path)
    return path
