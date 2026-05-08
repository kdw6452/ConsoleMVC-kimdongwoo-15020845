from controllers.base_controller import BaseController
from models.order import OrderStatus
from models.order_repository import OrderRepository
from models.sample_repository import SampleRepository
from views.base_view import BaseView
from views.dto import SampleDto


class MonitoringController(BaseController):
    def __init__(
        self,
        sample_repo: SampleRepository,
        order_repo: OrderRepository,
        view: BaseView,
    ) -> None:
        self._sample_repo = sample_repo
        self._order_repo = order_repo
        self._view = view

    def run(self) -> None:
        status_counts = {
            status.value: len(self._order_repo.get_by_status(status))
            for status in OrderStatus
        }
        samples = self._sample_repo.get_all()
        stock = [SampleDto(id=s.id, name=s.name, stock=s.stock) for s in samples]
        self._view.show_monitoring(status_counts, stock)
