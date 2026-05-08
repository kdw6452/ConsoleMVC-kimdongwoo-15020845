from dataclasses import dataclass, field
from enum import Enum


class OrderStatus(Enum):
    PENDING   = "PENDING"
    CONFIRMED = "CONFIRMED"
    REJECTED  = "REJECTED"
    SHIPPED   = "SHIPPED"


@dataclass
class Order:
    sample_id: int
    quantity: int
    customer: str
    status: OrderStatus = field(default_factory=lambda: OrderStatus.PENDING)
    id: int = field(default=0, init=False)
