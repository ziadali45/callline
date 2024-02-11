import pytest

from callline.store import Store
from harness import Seeder


@pytest.fixture()
def store(tmp_path):
    opened = Store.open(tmp_path / "centre.db")
    yield opened
    opened.close()


@pytest.fixture()
def seeder(store):
    return Seeder(store)


@pytest.fixture()
def db_path(tmp_path):
    path = tmp_path / "centre.db"
    Store.open(path).close()
    return path
