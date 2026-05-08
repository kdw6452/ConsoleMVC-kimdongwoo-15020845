from enum import Enum

from controllers.base_controller import BaseController
from controllers.monitoring_controller import MonitoringController
from controllers.order_controller import OrderController
from controllers.production_controller import ProductionController
from controllers.sample_controller import SampleController
from controllers.shipping_controller import ShippingController
from views.base_view import BaseView


class MainMenu(Enum):
    SAMPLE     = "1"
    ORDER      = "2"
    MONITORING = "3"
    SHIPPING   = "4"
    PRODUCTION = "5"
    EXIT       = "0"


class MainController(BaseController):
    def __init__(
        self,
        view: BaseView,
        sample_ctrl: SampleController,
        order_ctrl: OrderController,
        monitoring_ctrl: MonitoringController,
        shipping_ctrl: ShippingController,
        production_ctrl: ProductionController,
    ) -> None:
        self._view           = view
        self._sample_ctrl    = sample_ctrl
        self._order_ctrl     = order_ctrl
        self._monitoring_ctrl = monitoring_ctrl
        self._shipping_ctrl  = shipping_ctrl
        self._production_ctrl = production_ctrl

    def run(self) -> None:
        options = [
            "1. 시료관리",
            "2. 주문  (접수 / 승인 / 거절)",
            "3. 모니터링",
            "4. 출고처리",
            "5. 생산라인",
            "0. 종료",
        ]
        while True:
            choice = self._view.prompt_menu_choice("메인 메뉴", options)
            try:
                menu = MainMenu(choice)
            except ValueError:
                self._view.show_error("올바른 번호를 입력하세요.")
                continue

            if menu == MainMenu.EXIT:
                self._view.show_message("프로그램을 종료합니다.")
                break
            elif menu == MainMenu.SAMPLE:
                self._sample_ctrl.run()
            elif menu == MainMenu.ORDER:
                self._order_ctrl.run()
            elif menu == MainMenu.MONITORING:
                self._monitoring_ctrl.run()
            elif menu == MainMenu.SHIPPING:
                self._shipping_ctrl.run()
            elif menu == MainMenu.PRODUCTION:
                self._production_ctrl.run()
