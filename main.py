from models.order_repository import InMemoryOrderRepository
from models.sample_repository import InMemorySampleRepository
from views.console_view import ConsoleView
from controllers.monitoring_controller import MonitoringController
from controllers.order_controller import OrderController
from controllers.production_controller import ProductionController
from controllers.sample_controller import SampleController
from controllers.shipping_controller import ShippingController
from controllers.main_controller import MainController

if __name__ == "__main__":
    sample_repo = InMemorySampleRepository()
    order_repo  = InMemoryOrderRepository()
    view        = ConsoleView()

    controller = MainController(
        view=view,
        sample_ctrl=SampleController(sample_repo, view),
        order_ctrl=OrderController(sample_repo, order_repo, view),
        monitoring_ctrl=MonitoringController(sample_repo, order_repo, view),
        shipping_ctrl=ShippingController(order_repo, view),
        production_ctrl=ProductionController(order_repo, view),
    )
    controller.run()
