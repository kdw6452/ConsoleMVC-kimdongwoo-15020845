from dataclasses import dataclass, field


@dataclass
class Sample:
    name: str
    stock: int = 0
    id: int = field(default=0, init=False)
