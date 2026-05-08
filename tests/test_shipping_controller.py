import pytest
from unittest.mock import MagicMock

from controllers.shipping_controller import ShippingController
from models.order import Order, OrderStatus


@pytest.fixture
def setup():
    order_repo = MagicMock()
    view       = MagicMock()
    ctrl = ShippingController(order_repo, view)
    return ctrl, order_repo, view


def _make_confirmed_order(order_id: int = 1) -> Order:
    order = Order(sample_id=1, quantity=5, customer="Kim")
    order.id = order_id
    order.status = OrderStatus.CONFIRMED
    return order


def test_ship_success(setup):
    ctrl, order_repo, view = setup
    order_repo.get_by_status.return_value = [_make_confirmed_order()]
    view.prompt_input.return_value = "1"
    order_repo.update_status.return_value = _make_confirmed_order()

    ctrl.run()

    order_repo.update_status.assert_called_once_with(1, OrderStatus.SHIPPED)
    view.show_message.assert_called_once()


def test_no_confirmed_orders(setup):
    ctrl, order_repo, view = setup
    order_repo.get_by_status.return_value = []

    ctrl.run()

    view.show_message.assert_called_once()
    order_repo.update_status.assert_not_called()


def test_ship_invalid_id_not_integer(setup):
    ctrl, order_repo, view = setup
    order_repo.get_by_status.return_value = [_make_confirmed_order()]
    view.prompt_input.return_value = "abc"

    ctrl.run()

    order_repo.update_status.assert_not_called()
    view.show_error.assert_called_once()


def test_ship_order_not_found(setup):
    ctrl, order_repo, view = setup
    order_repo.get_by_status.return_value = [_make_confirmed_order()]
    view.prompt_input.return_value = "99"
    order_repo.update_status.side_effect = ValueError("주문 ID 99를 찾을 수 없습니다.")

    ctrl.run()

    view.show_error.assert_called_once()
