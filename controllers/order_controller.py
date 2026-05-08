from enum import Enum

from controllers.base_controller import BaseController
from models.order import Order, OrderStatus
from models.order_repository import OrderRepository
from models.sample_repository import SampleRepository
from views.base_view import BaseView
from views.dto import OrderDto


class OrderMenu(Enum):
    PLACE   = "1"
    APPROVE = "2"
    REJECT  = "3"
    BACK    = "0"


class OrderController(BaseController):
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
        options = ["1. 고객 주문 접수", "2. 주문 승인", "3. 주문 거절", "0. 뒤로"]
        while True:
            choice = self._view.prompt_menu_choice("주문 관리", options)
            try:
                menu = OrderMenu(choice)
            except ValueError:
                self._view.show_error("올바른 번호를 입력하세요.")
                continue

            if menu == OrderMenu.BACK:
                break
            elif menu == OrderMenu.PLACE:
                self._handle_place()
            elif menu == OrderMenu.APPROVE:
                self._handle_approve()
            elif menu == OrderMenu.REJECT:
                self._handle_reject()

    def _handle_place(self) -> None:
        try:
            sample_id = int(self._view.prompt_input("시료 ID: ").strip())
            quantity  = int(self._view.prompt_input("수량: ").strip())
        except ValueError:
            self._view.show_error("ID와 수량은 정수여야 합니다.")
            return
        if quantity <= 0:
            self._view.show_error("수량은 1 이상이어야 합니다.")
            return
        customer = self._view.prompt_input("고객명: ").strip()
        if not customer:
            self._view.show_error("고객명은 공백일 수 없습니다.")
            return
        sample = self._sample_repo.get_by_id(sample_id)
        if sample is None:
            self._view.show_error(f"시료 ID {sample_id}를 찾을 수 없습니다.")
            return
        order = self._order_repo.add(
            Order(sample_id=sample_id, quantity=quantity, customer=customer)
        )
        self._view.show_message(
            f"주문 접수 완료 (ID: {order.id}, 상태: {order.status.value})"
        )

    def _handle_approve(self) -> None:
        try:
            order_id = int(self._view.prompt_input("승인할 주문 ID: ").strip())
            self._order_repo.update_status(order_id, OrderStatus.CONFIRMED)
            self._view.show_message(f"주문 {order_id} 승인 완료.")
        except ValueError as e:
            self._view.show_error(str(e))

    def _handle_reject(self) -> None:
        try:
            order_id = int(self._view.prompt_input("거절할 주문 ID: ").strip())
            self._order_repo.update_status(order_id, OrderStatus.REJECTED)
            self._view.show_message(f"주문 {order_id} 거절 완료.")
        except ValueError as e:
            self._view.show_error(str(e))
