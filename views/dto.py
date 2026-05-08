from dataclasses import dataclass


@dataclass
class SampleDto:
    id: int
    name: str
    stock: int


@dataclass
class OrderDto:
    id: int
    sample_name: str
    quantity: int
    customer: str
    status: str
