import allure
from selenium.webdriver.common.by import By

from page_object.base_page import BasePage


class CurrencyPage(BasePage):
    CURRENCY_TOGGLE = (By.CSS_SELECTOR, "#form-currency .dropdown-toggle")
    CURRENT_SYMBOL = (By.CSS_SELECTOR, "#form-currency .dropdown-toggle strong")

    @allure.step("Выбрать валюту {code}")
    def select_currency(self, code):
        """Выбирает валюту по коду: EUR, GBP или USD."""
        self.element(self.CURRENCY_TOGGLE).click()
        self.element((By.NAME, code)).click()

    def current_symbol(self, expected):
        return self.wait_text(self.CURRENT_SYMBOL, expected)
