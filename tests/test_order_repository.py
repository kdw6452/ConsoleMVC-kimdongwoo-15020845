import pytest

from models.order import Order, OrderStatus
from models.order_repository import InMemoryOrderRepository


@pytest.fixture
def repo():
    return InMemoryOrderRepository()


def test_add_and_get_by_status_pending(repo):
    repo.add(Order(sample_id=1, quantity=10, customer="Kim"))
    assert len(repo.get_by_status(OrderStatus.PENDING)) == 1


def test_pending_to_confirmed(repo):
    order = repo.add(Order(sample_id=1, quantity=5, customer="Lee"))
    updated = repo.update_status(order.id, OrderStatus.CONFIRMED)
    assert updated.status == OrderStatus.CONFIRMED


def test_confirmed_to_shipped(repo):
    order = repo.add(Order(sample_id=1, quantity=5, customer="Park"))
    repo.update_status(order.id, OrderStatus.CONFIRMED)
    updated = repo.update_status(order.id, OrderStatus.SHIPPED)
    assert updated.status == OrderStatus.SHIPPED


def test_pending_to_rejected(repo):
    order = repo.add(Order(sample_id=1, quantity=3, customer="Choi"))
    updated = repo.update_status(order.id, OrderStatus.REJECTED)
    assert updated.status == OrderStatus.REJECTED


def test_invalid_transition_pending_to_shipped(repo):
    order = repo.add(Order(sample_id=1, quantity=5, customer="Jung"))
    with pytest.raises(ValueError):
        repo.update_status(order.id, OrderStatus.SHIPPED)


def test_invalid_transition_rejected_to_confirmed(repo):
    order = repo.add(Order(sample_id=1, quantity=5, customer="Han"))
    repo.update_status(order.id, OrderStatus.REJECTED)
    with pytest.raises(ValueError):
        repo.update_status(order.id, OrderStatus.CONFIRMED)


def test_nonexistent_order_raises(repo):
    with pytest.raises(ValueError):
        repo.update_status(999, OrderStatus.CONFIRMED)
