import pytest
from unittest.mock import MagicMock

from controllers.production_controller import ProductionController
from models.order import Order, OrderStatus


@pytest.fixture
def setup():
    order_repo = MagicMock()
    view       = MagicMock()
    ctrl = ProductionController(order_repo, view)
    return ctrl, order_repo, view


def _make_order(order_id: int, status: OrderStatus) -> Order:
    o = Order(sample_id=1, quantity=3, customer="Test")
    o.id = order_id
    o.status = status
    return o


def test_run_calls_show_production(setup):
    ctrl, order_repo, view = setup
    order_repo.get_by_status.return_value = []

    ctrl.run()

    view.show_production.assert_called_once()


def test_producing_and_waiting_lists_passed_correctly(setup):
    ctrl, order_repo, view = setup

    def fake_get(status):
        if status == OrderStatus.CONFIRMED:
            return [_make_order(1, OrderStatus.CONFIRMED)]
        if status == OrderStatus.PENDING:
            return [_make_order(2, OrderStatus.PENDING), _make_order(3, OrderStatus.PENDING)]
        return []

    order_repo.get_by_status.side_effect = fake_get

    ctrl.run()

    args = view.show_production.call_args[1]
    assert len(args["producing"]) == 1
    assert len(args["waiting"]) == 2
