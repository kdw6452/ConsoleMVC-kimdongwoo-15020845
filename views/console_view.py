from views.base_view import BaseView
from views.dto import OrderDto, SampleDto


class ConsoleView(BaseView):
    def show_samples(self, samples: list[SampleDto]) -> None:
        if not samples:
            print("  등록된 시료가 없습니다.")
            return
        print(f"\n  {'ID':<5} {'이름':<20} {'재고':>6}")
        print(f"  {'-' * 35}")
        for s in samples:
            print(f"  [{s.id:<3}] {s.name:<20} {s.stock:>6}")

    def show_orders(self, orders: list[OrderDto]) -> None:
        if not orders:
            print("  주문이 없습니다.")
            return
        print(f"\n  {'ID':<5} {'고객':<12} {'시료':<15} {'수량':>5} {'상태':<12}")
        print(f"  {'-' * 55}")
        for o in orders:
            print(f"  [{o.id:<3}] {o.customer:<12} {o.sample_name:<15} {o.quantity:>5} {o.status:<12}")

    def show_monitoring(
        self, status_counts: dict[str, int], stock: list[SampleDto]
    ) -> None:
        print("\n  [상태별 주문 수]")
        for status, count in status_counts.items():
            print(f"    {status:<12}: {count}건")
        print("\n  [시료별 재고 현황]")
        if not stock:
            print("    등록된 시료가 없습니다.")
        for s in stock:
            print(f"    [{s.id}] {s.name}: {s.stock}개")

    def show_production(
        self, producing: list[OrderDto], waiting: list[OrderDto]
    ) -> None:
        print("\n  [현재 생산 중 — CONFIRMED]")
        self.show_orders(producing)
        print("\n  [생산 대기 큐 — PENDING]")
        self.show_orders(waiting)

    def show_message(self, message: str) -> None:
        print(f"  >> {message}")

    def show_error(self, error: str) -> None:
        print(f"  [오류] {error}")

    def prompt_input(self, prompt: str) -> str:
        return input(f"  {prompt}")

    def prompt_menu_choice(self, title: str, options: list[str]) -> str:
        print(f"\n{'=' * 40}")
        print(f"  {title}")
        print(f"{'=' * 40}")
        for option in options:
            print(f"  {option}")
        print(f"{'=' * 40}")
        return input("선택 > ").strip()
