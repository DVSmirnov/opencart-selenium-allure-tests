import allure
import pytest

from page_object.currency_page import CurrencyPage

pytestmark = allure.feature("Витрина")


@allure.title("Смена валюты на {code}")
@pytest.mark.parametrize(
    "code, symbol",
    [("GBP", "£"), ("USD", "$"), ("EUR", "€")],
    ids=["GBP", "USD", "EUR"],
)
def test_switch_currency(browser, code, symbol):
    currency_page = CurrencyPage(browser)
    currency_page.open()

    currency_page.select_currency(code)

    assert currency_page.current_symbol(symbol) == symbol
