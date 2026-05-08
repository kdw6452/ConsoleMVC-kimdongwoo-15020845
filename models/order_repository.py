from abc import ABC, abstractmethod

from models.order import Order, OrderStatus


_ALLOWED_TRANSITIONS: dict[OrderStatus, set[OrderStatus]] = {
    OrderStatus.PENDING:   {OrderStatus.CONFIRMED, OrderStatus.REJECTED},
    OrderStatus.CONFIRMED: {OrderStatus.SHIPPED},
    OrderStatus.REJECTED:  set(),
    OrderStatus.SHIPPED:   set(),
}


class OrderRepository(ABC):
    @abstractmethod
    def get_all(self) -> list[Order]: ...

    @abstractmethod
    def get_by_id(self, order_id: int) -> Order | None: ...

    @abstractmethod
    def add(self, order: Order) -> Order: ...

    @abstractmethod
    def update_status(self, order_id: int, new_status: OrderStatus) -> Order: ...

    @abstractmethod
    def get_by_status(self, status: OrderStatus) -> list[Order]: ...


class InMemoryOrderRepository(OrderRepository):
    def __init__(self) -> None:
        self._store: dict[int, Order] = {}
        self._next_id: int = 1

    def get_all(self) -> list[Order]:
        return list(self._store.values())

    def get_by_id(self, order_id: int) -> Order | None:
        return self._store.get(order_id)

    def add(self, order: Order) -> Order:
        order.id = self._next_id
        self._next_id += 1
        self._store[order.id] = order
        return order

    def update_status(self, order_id: int, new_status: OrderStatus) -> Order:
        order = self._store.get(order_id)
        if order is None:
            raise ValueError(f"주문 ID {order_id}를 찾을 수 없습니다.")
        allowed = _ALLOWED_TRANSITIONS[order.status]
        if new_status not in allowed:
            raise ValueError(
                f"{order.status.value} → {new_status.value} 전이는 허용되지 않습니다."
            )
        order.status = new_status
        return order

    def get_by_status(self, status: OrderStatus) -> list[Order]:
        return [o for o in self._store.values() if o.status == status]
