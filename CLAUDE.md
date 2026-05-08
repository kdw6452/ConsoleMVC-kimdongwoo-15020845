# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

ConsoleMVC_PoC는 Python 콘솔 애플리케이션 기반의 MVC(Model-View-Controller) 패턴 스켈레톤 코드 PoC(Proof of Concept)입니다. 패키지 구조와 역할 분리를 검증하는 것이 목적입니다.

## Run & Test

```bash
# 실행
python main.py

# 테스트 전체 실행
pytest

# 단일 테스트 실행
pytest tests/test_item_controller.py::TestItemController::test_list_items

# 커버리지 포함 실행
pytest --cov=. --cov-report=term-missing
```

## Architecture

MVC 패턴을 3개의 Python 패키지로 명확히 분리합니다.

```
ConsoleMVC_PoC/
├── main.py                          # 진입점 — 의존성 조립 및 애플리케이션 부트스트랩
├── models/
│   ├── sample.py                    # Sample 엔티티
│   ├── order.py                     # Order 엔티티 + OrderStatus Enum
│   ├── sample_repository.py         # SampleRepository ABC + InMemory 구현
│   └── order_repository.py          # OrderRepository ABC + InMemory 구현
├── views/
│   ├── dto.py                       # SampleDto / OrderDto (View 전용 표시 dataclass)
│   ├── base_view.py                 # BaseView ABC
│   └── console_view.py              # ConsoleView 구현체
├── controllers/
│   ├── base_controller.py           # BaseController ABC
│   ├── main_controller.py           # 메인 메뉴 루프 + 하위 컨트롤러 라우팅
│   ├── sample_controller.py         # 시료관리 (등록·목록·검색)
│   ├── order_controller.py          # 주문 (접수·승인·거절)
│   ├── monitoring_controller.py     # 모니터링 (상태별 집계·재고 현황)
│   ├── shipping_controller.py       # 출고처리 (CONFIRMED → SHIPPED)
│   └── production_controller.py     # 생산라인 (생산 중·대기 큐)
├── tests/
│   ├── test_sample_repository.py
│   ├── test_order_repository.py
│   ├── test_sample_controller.py
│   ├── test_order_controller.py
│   └── test_shipping_controller.py
└── docs/
    ├── PRD.md
    └── plan.md
```

### 계층 간 의존성 규칙

- **Controller** → Model, View 에 의존
- **Model** → View, Controller 에 의존 금지 (순수 데이터/로직)
- **View** → `dto.py`의 DTO만 수신, Controller 직접 호출 금지
- **main.py** → 모든 계층을 조립하는 유일한 Composition Root

### 역할 요약

| 계층 | 책임 |
|------|------|
| Model | 상태 보유, 비즈니스 규칙, 주문 상태 전이 |
| View DTO | `SampleDto` / `OrderDto` — Model과 View 사이의 표시 전용 변환 |
| View | `print()` / `input()` 독점, DTO 수신 후 렌더링 |
| Controller | 입력 해석, `enum.Enum` 메뉴 분기, Model→DTO 변환, `try/except` 에러 처리 |
