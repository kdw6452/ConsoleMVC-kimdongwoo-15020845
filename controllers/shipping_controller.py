from controllers.base_controller import BaseController
from models.order import OrderStatus
from models.order_repository import OrderRepository
from views.base_view import BaseView
from views.dto import OrderDto


class ShippingController(BaseController):
    def __init__(self, order_repo: OrderRepository, view: BaseView) -> None:
        self._order_repo = order_repo
        self._view = view

    def run(self) -> None:
        confirmed = self._order_repo.get_by_status(OrderStatus.CONFIRMED)
        if not confirmed:
            self._view.show_message("출고 가능한 주문(CONFIRMED)이 없습니다.")
            return
        self._view.show_orders(
            [
                OrderDto(
                    id=o.id,
                    sample_name=f"시료#{o.sample_id}",
                    quantity=o.quantity,
                    customer=o.customer,
                    status=o.status.value,
                )
                for o in confirmed
            ]
        )
        try:
            order_id = int(self._view.prompt_input("출고할 주문 ID: ").strip())
            self._order_repo.update_status(order_id, OrderStatus.SHIPPED)
            self._view.show_message(f"주문 {order_id} 출고 처리 완료.")
        except ValueError as e:
            self._view.show_error(str(e))
