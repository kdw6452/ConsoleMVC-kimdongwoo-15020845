from controllers.base_controller import BaseController
from models.order import OrderStatus
from models.order_repository import OrderRepository
from views.base_view import BaseView
from views.dto import OrderDto


class ProductionController(BaseController):
    def __init__(self, order_repo: OrderRepository, view: BaseView) -> None:
        self._order_repo = order_repo
        self._view = view

    def run(self) -> None:
        producing = self._order_repo.get_by_status(OrderStatus.CONFIRMED)
        waiting   = self._order_repo.get_by_status(OrderStatus.PENDING)
        self._view.show_production(
            producing=[self._to_dto(o) for o in producing],
            waiting=[self._to_dto(o) for o in waiting],
        )

    def _to_dto(self, o) -> OrderDto:
        return OrderDto(
            id=o.id,
            sample_name=f"시료#{o.sample_id}",
            quantity=o.quantity,
            customer=o.customer,
            status=o.status.value,
        )
