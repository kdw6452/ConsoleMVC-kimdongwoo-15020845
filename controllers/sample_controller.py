from enum import Enum

from controllers.base_controller import BaseController
from models.sample import Sample
from models.sample_repository import SampleRepository
from views.base_view import BaseView
from views.dto import SampleDto


class SampleMenu(Enum):
    REGISTER = "1"
    LIST     = "2"
    SEARCH   = "3"
    BACK     = "0"


class SampleController(BaseController):
    def __init__(self, repo: SampleRepository, view: BaseView) -> None:
        self._repo = repo
        self._view = view

    def run(self) -> None:
        options = ["1. 새로운 시료 등록", "2. 목록 조회", "3. 이름 검색", "0. 뒤로"]
        while True:
            choice = self._view.prompt_menu_choice("시료관리", options)
            try:
                menu = SampleMenu(choice)
            except ValueError:
                self._view.show_error("올바른 번호를 입력하세요.")
                continue

            if menu == SampleMenu.BACK:
                break
            elif menu == SampleMenu.REGISTER:
                self._handle_register()
            elif menu == SampleMenu.LIST:
                self._handle_list()
            elif menu == SampleMenu.SEARCH:
                self._handle_search()

    def _handle_register(self) -> None:
        name = self._view.prompt_input("시료 이름: ").strip()
        if not name:
            self._view.show_error("이름은 공백일 수 없습니다.")
            return
        if len(name) > 100:
            self._view.show_error("이름은 100자를 초과할 수 없습니다.")
            return
        stock_str = self._view.prompt_input("초기 재고: ").strip()
        try:
            stock = int(stock_str)
            if stock < 0:
                raise ValueError
        except ValueError:
            self._view.show_error("재고는 0 이상의 정수여야 합니다.")
            return
        sample = self._repo.add(Sample(name=name, stock=stock))
        self._view.show_message(f"시료 '{sample.name}' (ID: {sample.id}) 등록 완료.")

    def _handle_list(self) -> None:
        samples = self._repo.get_all()
        self._view.show_samples(
            [SampleDto(id=s.id, name=s.name, stock=s.stock) for s in samples]
        )

    def _handle_search(self) -> None:
        keyword = self._view.prompt_input("검색할 이름: ").strip()
        results = self._repo.get_by_name(keyword)
        self._view.show_samples(
            [SampleDto(id=s.id, name=s.name, stock=s.stock) for s in results]
        )
