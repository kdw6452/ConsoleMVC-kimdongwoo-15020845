from abc import ABC, abstractmethod

from views.dto import OrderDto, SampleDto


class BaseView(ABC):
    @abstractmethod
    def show_samples(self, samples: list[SampleDto]) -> None: ...

    @abstractmethod
    def show_orders(self, orders: list[OrderDto]) -> None: ...

    @abstractmethod
    def show_monitoring(
        self, status_counts: dict[str, int], stock: list[SampleDto]
    ) -> None: ...

    @abstractmethod
    def show_production(
        self, producing: list[OrderDto], waiting: list[OrderDto]
    ) -> None: ...

    @abstractmethod
    def show_message(self, message: str) -> None: ...

    @abstractmethod
    def show_error(self, error: str) -> None: ...

    @abstractmethod
    def prompt_input(self, prompt: str) -> str: ...

    @abstractmethod
    def prompt_menu_choice(self, title: str, options: list[str]) -> str: ...
