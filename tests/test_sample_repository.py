import pytest

from models.sample import Sample
from models.sample_repository import InMemorySampleRepository


@pytest.fixture
def repo():
    return InMemorySampleRepository()


def test_add_and_get_all(repo):
    repo.add(Sample(name="Alpha"))
    repo.add(Sample(name="Beta"))
    assert len(repo.get_all()) == 2


def test_id_auto_increment(repo):
    s1 = repo.add(Sample(name="A"))
    s2 = repo.add(Sample(name="B"))
    assert s1.id == 1
    assert s2.id == 2


def test_get_by_name_partial_match(repo):
    repo.add(Sample(name="Hydrogen"))
    repo.add(Sample(name="Helium"))
    repo.add(Sample(name="Oxygen"))
    results = repo.get_by_name("h")   # Hydrogen, Helium 모두 포함
    assert len(results) == 2


def test_get_by_name_case_insensitive(repo):
    repo.add(Sample(name="TestSample"))
    assert len(repo.get_by_name("test")) == 1
    assert len(repo.get_by_name("TEST")) == 1


def test_remove_success(repo):
    sample = repo.add(Sample(name="X"))
    assert repo.remove(sample.id) is True
    assert repo.get_by_id(sample.id) is None


def test_remove_nonexistent(repo):
    assert repo.remove(999) is False
