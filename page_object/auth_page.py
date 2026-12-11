import allure
from selenium.webdriver.common.by import By

from page_object.base_page import BasePage


class AuthPage(BasePage):
    PATH = "admin/"

    LOGIN = (By.CSS_SELECTOR, "#input-username")
    PASSWORD = (By.CSS_SELECTOR, "#input-password")
    LOGIN_BUTTON = (By.CSS_SELECTOR, "button[type='submit']")

    def login(self, username, password):
        # allure.step как контекст, а не декоратор: декоратор записал бы пароль в параметры шага
        with allure.step(f"Войти в админку под пользователем {username}"):
            self._input(self.element(self.LOGIN), username)
            self._input(self.element(self.PASSWORD), password)
            self.click(self.element(self.LOGIN_BUTTON))
