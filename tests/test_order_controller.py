import pytest
from unittest.mock import MagicMock

from controllers.order_controller import OrderController
from models.order import Order, OrderStatus
from models.sample import Sample


@pytest.fixture
def setup():
    sample_repo = MagicMock()
    order_repo  = MagicMock()
    view        = MagicMock()
    ctrl = OrderController(sample_repo, order_repo, view)
    return ctrl, sample_repo, order_repo, view


def test_place_order_success(setup):
    ctrl, sample_repo, order_repo, view = setup
    view.prompt_input.side_effect = ["1", "10", "Kim"]
    sample = Sample(name="Alpha", stock=100)
    sample.id = 1
    sample_repo.get_by_id.return_value = sample
    order = Order(sample_id=1, quantity=10, customer="Kim")
    order.id = 1
    order_repo.add.return_value = order

    ctrl._handle_place()

    order_repo.add.assert_called_once()
    view.show_message.assert_called_once()
    view.show_error.assert_not_called()


def test_place_order_invalid_id_input(setup):
    ctrl, sample_repo, order_repo, view = setup
    view.prompt_input.side_effect = ["abc"]

    ctrl._handle_place()

    order_repo.add.assert_not_called()
    view.show_error.assert_called_once()


def test_place_order_sample_not_found(setup):
    ctrl, sample_repo, order_repo, view = setup
    view.prompt_input.side_effect = ["99", "5", "Kim"]
    sample_repo.get_by_id.return_value = None

    ctrl._handle_place()

    order_repo.add.assert_not_called()
    view.show_error.assert_called_once()


def test_place_order_zero_quantity(setup):
    ctrl, sample_repo, order_repo, view = setup
    view.prompt_input.side_effect = ["1", "0", "Kim"]

    ctrl._handle_place()

    order_repo.add.assert_not_called()
    view.show_error.assert_called_once()


def test_approve_success(setup):
    ctrl, _, order_repo, view = setup
    view.prompt_input.return_value = "1"
    order = Order(sample_id=1, quantity=5, customer="Lee")
    order.id = 1
    order.status = OrderStatus.CONFIRMED
    order_repo.update_status.return_value = order

    ctrl._handle_approve()

    order_repo.update_status.assert_called_once_with(1, OrderStatus.CONFIRMED)
    view.show_message.assert_called_once()


def test_approve_invalid_transition(setup):
    ctrl, _, order_repo, view = setup
    view.prompt_input.return_value = "1"
    order_repo.update_status.side_effect = ValueError("전이 불가")

    ctrl._handle_approve()

    view.show_error.assert_called_once()


def test_reject_success(setup):
    ctrl, _, order_repo, view = setup
    view.prompt_input.return_value = "2"
    order = Order(sample_id=1, quantity=3, customer="Park")
    order.id = 2
    order.status = OrderStatus.REJECTED
    order_repo.update_status.return_value = order

    ctrl._handle_reject()

    order_repo.update_status.assert_called_once_with(2, OrderStatus.REJECTED)
    view.show_message.assert_called_once()


def test_place_order_empty_customer(setup):
    ctrl, sample_repo, order_repo, view = setup
    view.prompt_input.side_effect = ["1", "5", ""]
    sample = Sample(name="Beta", stock=50)
    sample.id = 1
    sample_repo.get_by_id.return_value = sample

    ctrl._handle_place()

    order_repo.add.assert_not_called()
    view.show_error.assert_called_once()


def test_run_invalid_choice_shows_error(setup):
    ctrl, _, _, view = setup
    view.prompt_menu_choice.side_effect = ["9", "0"]

    ctrl.run()

    view.show_error.assert_called_once()
