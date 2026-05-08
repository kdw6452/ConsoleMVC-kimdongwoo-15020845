import pytest
from unittest.mock import MagicMock

from controllers.sample_controller import SampleController
from models.sample import Sample
from views.dto import SampleDto


@pytest.fixture
def setup():
    repo = MagicMock()
    view = MagicMock()
    ctrl = SampleController(repo, view)
    return ctrl, repo, view


def test_register_success(setup):
    ctrl, repo, view = setup
    view.prompt_input.side_effect = ["Apple", "50"]
    sample = Sample(name="Apple", stock=50)
    sample.id = 1
    repo.add.return_value = sample

    ctrl._handle_register()

    repo.add.assert_called_once()
    view.show_message.assert_called_once()
    view.show_error.assert_not_called()


def test_register_empty_name(setup):
    ctrl, repo, view = setup
    view.prompt_input.return_value = "   "

    ctrl._handle_register()

    repo.add.assert_not_called()
    view.show_error.assert_called_once()


def test_register_name_too_long(setup):
    ctrl, repo, view = setup
    view.prompt_input.return_value = "A" * 101

    ctrl._handle_register()

    repo.add.assert_not_called()
    view.show_error.assert_called_once()


def test_register_invalid_stock(setup):
    ctrl, repo, view = setup
    view.prompt_input.side_effect = ["ValidName", "abc"]

    ctrl._handle_register()

    repo.add.assert_not_called()
    view.show_error.assert_called_once()


def test_register_negative_stock(setup):
    ctrl, repo, view = setup
    view.prompt_input.side_effect = ["ValidName", "-5"]

    ctrl._handle_register()

    repo.add.assert_not_called()
    view.show_error.assert_called_once()


def test_list_calls_show_samples(setup):
    ctrl, repo, view = setup
    s = Sample(name="X", stock=10)
    s.id = 1
    repo.get_all.return_value = [s]

    ctrl._handle_list()

    view.show_samples.assert_called_once()
    args = view.show_samples.call_args[0][0]
    assert isinstance(args[0], SampleDto)


def test_search_calls_get_by_name(setup):
    ctrl, repo, view = setup
    view.prompt_input.return_value = "Ox"
    repo.get_by_name.return_value = []

    ctrl._handle_search()

    repo.get_by_name.assert_called_once_with("Ox")
    view.show_samples.assert_called_once()


def test_run_invalid_choice_shows_error(setup):
    ctrl, repo, view = setup
    # 잘못된 입력 1회 후 BACK으로 종료
    view.prompt_menu_choice.side_effect = ["9", "0"]

    ctrl.run()

    view.show_error.assert_called_once()


def test_run_routes_to_register(setup):
    ctrl, repo, view = setup
    view.prompt_menu_choice.side_effect = ["1", "0"]
    view.prompt_input.side_effect = ["   "]   # 빈 이름 → show_error 후 루프 재진입

    ctrl.run()

    view.show_error.assert_called_once()
