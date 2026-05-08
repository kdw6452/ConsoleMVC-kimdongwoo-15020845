# ConsoleMVC_PoC — 구현 계획

> PRD v0.3 기준. 설계 결정사항 모두 확정.

---

## Phase 0 — 프로젝트 셋업

- [ ] 디렉토리 골격 생성 + 각 디렉토리에 `__init__.py` 추가
  ```
  models/  views/  controllers/  tests/
  ```
- [ ] `.gitignore` 작성 (`__pycache__/`, `.pytest_cache/`, `*.pyc`, `.coverage`)
- [ ] `requirements.txt` 작성 (`pytest`, `pytest-cov`)

---

## Phase 1 — Model 계층

> 다른 계층에 의존하지 않으므로 가장 먼저 구현한다.

- [ ] **`models/sample.py`** — `Sample` dataclass
  - 필드: `name: str`, `stock: int = 0`, `id: int = field(default=0, init=False)`

- [ ] **`models/order.py`** — `OrderStatus` Enum + `Order` dataclass
  - `OrderStatus`: `PENDING` / `CONFIRMED` / `REJECTED` / `SHIPPED`
  - `Order` 필드: `sample_id`, `quantity`, `customer`, `status=PENDING`, `id(자동)`

- [ ] **`models/sample_repository.py`** — `SampleRepository(ABC)` + `InMemorySampleRepository`
  - 추상 메서드: `get_all`, `get_by_id`, `get_by_name`, `add`, `remove`
  - `get_by_name`: 부분 일치 검색 (`name` 포함 여부)

- [ ] **`models/order_repository.py`** — `OrderRepository(ABC)` + `InMemoryOrderRepository`
  - 추상 메서드: `get_all`, `get_by_id`, `add`, `update_status`, `get_by_status`
  - `update_status`: 허용되지 않는 전이(`PENDING→SHIPPED` 등) 시 `ValueError`

---

## Phase 2 — View 계층

> Phase 1 완료 후 진행. `print()`/`input()` 은 이 계층에만 존재한다.

- [ ] **`views/dto.py`** — View 전용 표시 dataclass
  - `SampleDto`: `id`, `name`, `stock`
  - `OrderDto`: `id`, `sample_name`, `quantity`, `customer`, `status`(str)

- [ ] **`views/base_view.py`** — `BaseView(ABC)`
  - 추상 메서드: `show_samples`, `show_orders`, `show_monitoring`, `show_message`, `show_error`, `prompt_input`, `prompt_menu_choice`

- [ ] **`views/console_view.py`** — `ConsoleView(BaseView)` 구현체
  - `show_samples`: `[id] name (재고: n)` 형식
  - `show_orders`: `[id] 고객 | 시료 | 수량 | 상태` 형식
  - `show_monitoring`: 상태별 주문 수 테이블 + 시료별 재고 목록
  - `prompt_menu_choice`: 제목 + 옵션 번호 목록 출력 후 `input()` 반환

---

## Phase 3 — Controller 계층

> Phase 1, 2 완료 후 진행.

- [ ] **`controllers/base_controller.py`** — `BaseController(ABC)`
  - 추상 메서드: `run() -> None`

- [ ] **`controllers/sample_controller.py`** — `SampleController`
  - `SampleMenu` Enum 정의 (REGISTER / LIST / SEARCH / BACK)
  - `_handle_register()`: 이름·재고 입력 → 유효성 검사 → `repo.add()` → `SampleDto` 변환 → `view.show_message()`
  - `_handle_list()`: `repo.get_all()` → `SampleDto` 변환 → `view.show_samples()`
  - `_handle_search()`: 이름 입력 → `repo.get_by_name()` → `view.show_samples()`

- [ ] **`controllers/order_controller.py`** — `OrderController`
  - `OrderMenu` Enum 정의 (PLACE / APPROVE / REJECT / BACK)
  - `_handle_place()`: 시료 ID·수량·고객명 입력 → `order_repo.add(Order(...))` → `OrderDto` 변환
  - `_handle_approve()`: 주문 ID 입력 → `order_repo.update_status(CONFIRMED)` (try/except)
  - `_handle_reject()`: 주문 ID 입력 → `order_repo.update_status(REJECTED)` (try/except)

- [ ] **`controllers/monitoring_controller.py`** — `MonitoringController`
  - `run()`: 상태별 주문 수(`get_by_status` 집계) + 시료별 재고 → `view.show_monitoring()`

- [ ] **`controllers/shipping_controller.py`** — `ShippingController`
  - `run()`: `CONFIRMED` 주문 목록 출력 → 주문 ID 입력 → `update_status(SHIPPED)` (try/except)

- [ ] **`controllers/production_controller.py`** — `ProductionController`
  - `run()`: `CONFIRMED` 상태(생산 중) 목록 + `PENDING` 상태(생산 대기 큐) 목록 출력

- [ ] **`controllers/main_controller.py`** — `MainController`
  - `MainMenu` Enum 정의 (SAMPLE / ORDER / MONITORING / SHIPPING / PRODUCTION / EXIT)
  - 메인 이벤트 루프: 입력 → Enum 매핑(try/except `ValueError`) → 하위 컨트롤러 `run()` 호출

---

## Phase 4 — Composition Root

- [ ] **`main.py`**
  - Repository 2개, View 1개, 하위 Controller 5개, MainController 순서로 생성·주입
  - `if __name__ == "__main__":` 가드 안에서 `main_controller.run()` 호출

---

## Phase 5 — 테스트

- [ ] **`tests/test_sample_repository.py`**
  - `add` 후 `get_all` 반환 확인
  - `get_by_name` 부분 일치 검색 확인
  - `remove` 성공 / 없는 ID 실패 확인

- [ ] **`tests/test_order_repository.py`**
  - `add` 후 `get_by_status(PENDING)` 반환 확인
  - `PENDING → CONFIRMED` 전이 성공
  - `PENDING → SHIPPED` 전이 → `ValueError` 발생 확인
  - `CONFIRMED → SHIPPED` 전이 성공

- [ ] **`tests/test_sample_controller.py`** (`MagicMock` 사용)
  - 등록 성공: `repo.add()` 호출 및 `view.show_message()` 호출 확인
  - 등록 실패(빈 이름): `view.show_error()` 호출 확인
  - 검색: `repo.get_by_name()` 호출 및 `view.show_samples()` 호출 확인

- [ ] **`tests/test_order_controller.py`** (`MagicMock` 사용)
  - 주문 접수: `order_repo.add()` 호출 확인
  - 승인 성공: `update_status(CONFIRMED)` 호출 확인
  - 승인 실패(`ValueError`): `view.show_error()` 호출 확인
  - 거절: `update_status(REJECTED)` 호출 확인

- [ ] **`tests/test_shipping_controller.py`** (`MagicMock` 사용)
  - 출고 성공: `update_status(SHIPPED)` 호출 확인
  - 출고 실패(비정수 ID): `view.show_error()` 호출 확인

---

## Phase 6 — 수용 기준 검증

- [ ] `python main.py` 실행 후 5개 메뉴 수동 동작 확인
- [ ] `pytest` 전체 통과
- [ ] `pytest --cov` Controller / Model 커버리지 80% 이상
- [ ] `grep -rn "print\|input" models/ controllers/` → 결과 없음 확인
- [ ] `grep -rn "from views\|from controllers" models/` → 결과 없음 확인

---

## 구현 순서 요약

```
Phase 0 → Phase 1 → Phase 2 → Phase 3 ─────────────────────────────────┐
  셋업      Model      View    sample / order / monitoring               │
                               shipping / production / main_ctrl         │
                                                                          ▼
                                                           Phase 4 → Phase 5 → Phase 6
                                                            main.py   테스트    검증
```

Phase 1과 Phase 2는 서로 독립적이므로 병렬 구현 가능하다.  
Phase 3 내 하위 컨트롤러 5개도 서로 독립적이므로 병렬 구현 가능하다.
