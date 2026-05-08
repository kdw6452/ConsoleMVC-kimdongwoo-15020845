# ConsoleMVC_PoC — 기술 명세서 (PRD)

> **문서 버전**: 0.3  
> **작성일**: 2026-05-08  
> **목적**: Python 콘솔 애플리케이션 MVC 스켈레톤 PoC의 패키지 구조, 역할 분리, 구현 계약을 정의한다.

---

## 1. 배경 및 목표

### 1.1 배경
시료(Sample) 관리 및 주문·생산 흐름을 콘솔에서 처리하는 시스템을 MVC 패턴으로 구성하는 기준 골격이 필요하다. 이 PoC는 실제 프로덕션 기능 없이 **구조 검증**에 집중한다.

### 1.2 목표 (In-Scope)
- Model / View / Controller 3계층 패키지 구조 확립
- 계층 간 단방향 의존성 규칙 시범 적용
- 콘솔 I/O를 View 계층으로 완전 격리
- 5개 메뉴 도메인(시료관리·주문·모니터링·출고·생산라인)으로 MVC 루프 동작 검증

### 1.3 비목표 (Out-of-Scope)
- 영속성 스토리지(DB, 파일 I/O)
- 네트워크 통신, REST API
- 인증 / 권한 관리
- 비동기(asyncio) 패턴 적용 (2차 PoC에서 검토)

---

## 2. 기술 스택

| 항목 | 선택 |
|------|------|
| 언어 | Python 3.12+ |
| 추상화 | `abc.ABC` / `@abstractmethod` |
| 메뉴 상수 | `enum.Enum` |
| 테스트 프레임워크 | pytest |
| Mock | `unittest.mock.MagicMock` |
| 의존성 관리 | `requirements.txt` (pytest, pytest-cov) |
| DI 컨테이너 | 없음 — `main.py` 수동 생성자 주입 |

---

## 3. 패키지 구조

```
ConsoleMVC_PoC/
├── main.py                          # Composition Root
├── models/
│   ├── __init__.py
│   ├── sample.py                    # Sample 엔티티
│   ├── order.py                     # Order 엔티티 + OrderStatus enum
│   ├── sample_repository.py         # SampleRepository ABC + InMemory 구현
│   └── order_repository.py          # OrderRepository ABC + InMemory 구현
├── views/
│   ├── __init__.py
│   ├── dto.py                       # View 전용 표시 dataclass (SampleDto, OrderDto)
│   ├── base_view.py                 # BaseView ABC
│   └── console_view.py              # ConsoleView 구현체
├── controllers/
│   ├── __init__.py
│   ├── base_controller.py           # BaseController ABC
│   ├── main_controller.py           # 메인 메뉴 루프 + 하위 컨트롤러 라우팅
│   ├── sample_controller.py         # 시료관리
│   ├── order_controller.py          # 주문(접수·승인·거절)
│   ├── monitoring_controller.py     # 모니터링
│   ├── shipping_controller.py       # 출고처리
│   └── production_controller.py     # 생산라인
├── tests/
│   ├── __init__.py
│   ├── test_sample_repository.py
│   ├── test_order_repository.py
│   ├── test_sample_controller.py
│   ├── test_order_controller.py
│   └── test_shipping_controller.py
└── docs/
    ├── PRD.md
    └── plan.md
```

---

## 4. 도메인 모델

### 4.1 엔티티

```python
# models/sample.py
from dataclasses import dataclass, field

@dataclass
class Sample:
    name: str
    stock: int = 0
    id: int = field(default=0, init=False)
```

```python
# models/order.py
from dataclasses import dataclass, field
from enum import Enum

class OrderStatus(Enum):
    PENDING   = "PENDING"     # 접수 대기
    CONFIRMED = "CONFIRMED"   # 생산라인 승인
    REJECTED  = "REJECTED"    # 생산라인 거절
    SHIPPED   = "SHIPPED"     # 출고 완료

@dataclass
class Order:
    sample_id: int
    quantity: int
    customer: str
    status: OrderStatus = OrderStatus.PENDING
    id: int = field(default=0, init=False)
```

### 4.2 주문 상태 흐름

```
[고객] 주문 접수
    PENDING
       │
       ├─ 승인 ──▶ CONFIRMED ──▶ SHIPPED (출고처리)
       └─ 거절 ──▶ REJECTED
```

**전이 규칙 (OrderRepository 책임)**
- `PENDING` → `CONFIRMED` / `REJECTED` 만 허용
- `CONFIRMED` → `SHIPPED` 만 허용
- 그 외 전이 시 `ValueError` 발생

---

## 5. 메뉴 구조 및 Enum

```python
# controllers/main_controller.py 또는 별도 menus.py
from enum import Enum

class MainMenu(Enum):
    SAMPLE     = "1"   # 시료관리
    ORDER      = "2"   # 주문
    MONITORING = "3"   # 모니터링
    SHIPPING   = "4"   # 출고처리
    PRODUCTION = "5"   # 생산라인
    EXIT       = "0"

class SampleMenu(Enum):
    REGISTER = "1"   # 새로운 시료 등록
    LIST     = "2"   # 목록 조회
    SEARCH   = "3"   # 이름 검색
    BACK     = "0"

class OrderMenu(Enum):
    PLACE    = "1"   # 고객 주문 접수
    APPROVE  = "2"   # 승인
    REJECT   = "3"   # 거절
    BACK     = "0"
```

화면 예시:

```
=== 메인 메뉴 ===
1. 시료관리
2. 주문
3. 모니터링
4. 출고처리
5. 생산라인
0. 종료
선택: _
```

---

## 6. 계층별 역할 정의

### 6.1 Model

**책임**
- 도메인 상태(데이터)를 보유한다.
- 비즈니스 규칙(상태 전이, 유효성 검사)을 캡슐화한다.
- `views` / `controllers` 패키지를 절대 import하지 않는다.

**불변 규칙**
- `Sample.name` 공백 불가, 최대 100자 (Controller가 검증 후 전달).
- `Order` 상태 전이는 Repository가 규칙 적용, 위반 시 `ValueError`.
- `id`는 Repository가 자동 부여.

---

### 6.2 View DTO

View가 Model 타입(`Sample`, `Order`)을 직접 받지 않고, 표시 전용 dataclass로 변환하여 수신한다. Controller가 변환을 담당한다.

```python
# views/dto.py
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
    status: str          # OrderStatus.value (문자열)
```

---

### 6.3 View

**책임**
- `print()` / `input()` 호출을 독점한다.
- `SampleDto` / `OrderDto` 등 DTO만 수신하여 렌더링한다.
- Controller를 호출하지 않는다 — 사용자 입력을 원시 `str`로만 반환한다.

```python
# views/base_view.py
from abc import ABC, abstractmethod
from views.dto import SampleDto, OrderDto

class BaseView(ABC):
    @abstractmethod
    def show_samples(self, samples: list[SampleDto]) -> None: ...

    @abstractmethod
    def show_orders(self, orders: list[OrderDto]) -> None: ...

    @abstractmethod
    def show_monitoring(self, status_counts: dict[str, int], stock: list[SampleDto]) -> None: ...

    @abstractmethod
    def show_message(self, message: str) -> None: ...

    @abstractmethod
    def show_error(self, error: str) -> None: ...

    @abstractmethod
    def prompt_input(self, prompt: str) -> str: ...

    @abstractmethod
    def prompt_menu_choice(self, title: str, options: list[str]) -> str: ...
```

**불변 규칙**
- `print()` / `input()` 은 `views/` 패키지 외부에 존재하지 않는다.
- View는 입력값을 `int()` 등으로 변환하지 않는다.

---

### 6.4 Controller

**책임**
- 사용자 입력을 해석하고 Model을 갱신한 뒤 DTO로 변환하여 View에 전달한다.
- `try/except`로 에러를 처리하고 `view.show_error()`로 사용자에게 알린다.
- Enum 값과 사용자 입력을 매핑하여 잘못된 선택을 방어한다.

```python
# controllers/base_controller.py
from abc import ABC, abstractmethod

class BaseController(ABC):
    @abstractmethod
    def run(self) -> None: ...
```

**MainController 역할**
- 메인 이벤트 루프 소유.
- `MainMenu` Enum으로 입력을 분기하여 각 하위 컨트롤러의 `run()`을 호출.

**하위 컨트롤러 목록**

| 클래스 | 담당 기능 |
|--------|-----------|
| `SampleController` | 시료 등록, 목록 조회, 이름 검색 |
| `OrderController` | 주문 접수, 승인, 거절 |
| `MonitoringController` | 상태별 주문 수, 시료별 재고 현황 |
| `ShippingController` | CONFIRMED 주문 출고 실행 |
| `ProductionController` | 생산 중 시료 확인, 생산 대기 큐 확인 |

---

### 6.5 main.py (Composition Root)

```python
# main.py
from models.sample_repository import InMemorySampleRepository
from models.order_repository import InMemoryOrderRepository
from views.console_view import ConsoleView
from controllers.sample_controller import SampleController
from controllers.order_controller import OrderController
from controllers.monitoring_controller import MonitoringController
from controllers.shipping_controller import ShippingController
from controllers.production_controller import ProductionController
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
```

---

## 7. 의존성 흐름도

```
main.py (Composition Root)
    │
    ▼
MainController
    ├──▶ SampleController      ──▶ SampleRepository, BaseView
    ├──▶ OrderController        ──▶ SampleRepository, OrderRepository, BaseView
    ├──▶ MonitoringController   ──▶ SampleRepository, OrderRepository, BaseView
    ├──▶ ShippingController     ──▶ OrderRepository, BaseView
    └──▶ ProductionController   ──▶ OrderRepository, BaseView

models/ ──X──▶ views/       (import 금지)
models/ ──X──▶ controllers/ (import 금지)
views/  ──X──▶ controllers/ (import 금지)
```

---

## 8. 테스트 전략

| 파일 | 대상 | 격리 |
|------|------|------|
| `test_sample_repository.py` | `InMemorySampleRepository` | 의존성 없음 |
| `test_order_repository.py` | `InMemoryOrderRepository` (상태 전이 포함) | 의존성 없음 |
| `test_sample_controller.py` | `SampleController` | `MagicMock` |
| `test_order_controller.py` | `OrderController` | `MagicMock` |
| `test_shipping_controller.py` | `ShippingController` | `MagicMock` |

---

## 9. 수용 기준 (Acceptance Criteria)

- [ ] `python main.py` 실행 시 5개 메뉴 모두 진입 및 기본 흐름 동작
- [ ] 주문 상태 전이 규칙 위반 시 `ValueError` → `view.show_error()` 출력
- [ ] `print()` / `input()` 이 `views/` 패키지 외부에 존재하지 않음
- [ ] `models/` 내 파일에 `from views` / `from controllers` import 없음
- [ ] `pytest` 전체 통과 (시나리오 10개 이상)
- [ ] `pytest --cov` Controller / Model 커버리지 80% 이상

---

## 10. 해결된 설계 결정

| 항목 | 결정 |
|------|------|
| View 입력 타입 | Model 직접 전달 금지 → `SampleDto` / `OrderDto` 변환 후 전달 |
| 메뉴 상수 | `enum.Enum` 사용 |
| 에러 처리 | Controller 내 `try/except` 담당, `view.show_error()` 로 출력 |
