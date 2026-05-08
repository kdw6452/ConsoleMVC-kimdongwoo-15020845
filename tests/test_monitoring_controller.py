import pytest
from unittest.mock import MagicMock

from controllers.monitoring_controller import MonitoringController
from models.order import Order, OrderStatus
from models.sample import Sample


@pytest.fixture
def setup():
    sample_repo = MagicMock()
    order_repo  = MagicMock()
    view        = MagicMock()
    ctrl = MonitoringController(sample_repo, order_repo, view)
    return ctrl, sample_repo, order_repo, view


def test_run_calls_show_monitoring(setup):
    ctrl, sample_repo, order_repo, view = setup
    s = Sample(name="A", stock=10)
    s.id = 1
    sample_repo.get_all.return_value = [s]
    order_repo.get_by_status.return_value = []

    ctrl.run()

    view.show_monitoring.assert_called_once()


def test_status_counts_include_all_statuses(setup):
    ctrl, sample_repo, order_repo, view = setup
    sample_repo.get_all.return_value = []

    def fake_get_by_status(status):
        if status == OrderStatus.PENDING:
            return [MagicMock(), MagicMock()]
        return []

    order_repo.get_by_status.side_effect = fake_get_by_status

    ctrl.run()

    args = view.show_monitoring.call_args[0]
    status_counts = args[0]
    assert status_counts["PENDING"] == 2
    assert status_counts["CONFIRMED"] == 0
