import allure
from selenium.webdriver.common.by import By

from page_object.base_page import BasePage


class RegisterPage(BasePage):
    # Меню «My Account» в шапке магазина
    MY_ACCOUNT = (By.CSS_SELECTOR, "#top-links .dropdown-toggle")
    REGISTER_LINK = (By.CSS_SELECTOR, "#top-links a[href*='account/register']")
    LOGIN_LINK = (By.CSS_SELECTOR, "#top-links a[href*='account/login']")
    LOGOUT_LINK = (By.CSS_SELECTOR, "#top-links a[href*='account/logout']")

    # Формы регистрации и входа
    FIRSTNAME = (By.ID, "input-firstname")
    LASTNAME = (By.ID, "input-lastname")
    EMAIL = (By.ID, "input-email")
    TELEPHONE = (By.ID, "input-telephone")
    PASSWORD = (By.ID, "input-password")
    PASSCONFIRM = (By.ID, "input-confirm")
    PRIVACY_POLICY = (By.CSS_SELECTOR, "input[name='agree']")
    SUBMIT = (By.CSS_SELECTOR, "#content form input[type='submit']")

    # Заголовки страниц
    HEADING = (By.CSS_SELECTOR, "#content h1")
    ACCOUNT_HEADING = (By.CSS_SELECTOR, "#content h2")

    def _open_account_menu(self, link):
        self.click(self.element(self.MY_ACCOUNT))
        self.click(self.element(link))

    def register_new_account(self, first_name, last_name, email, telephone, password, confirm_pass):
        # allure.step как контекст, а не декоратор: декоратор записал бы пароль в параметры шага
        with allure.step(f"Зарегистрировать покупателя {email}"):
            self.open()
            self._open_account_menu(self.REGISTER_LINK)
            self._input(self.element(self.FIRSTNAME), first_name)
            self._input(self.element(self.LASTNAME), last_name)
            self._input(self.element(self.EMAIL), email)
            self._input(self.element(self.TELEPHONE), telephone)
            self._input(self.element(self.PASSWORD), password)
            self._input(self.element(self.PASSCONFIRM), confirm_pass)
            self.click(self.element(self.PRIVACY_POLICY))
            self.click(self.element(self.SUBMIT))

    def login(self, email, password):
        with allure.step(f"Войти в личный кабинет под {email}"):
            self._open_account_menu(self.LOGIN_LINK)
            self._input(self.element(self.EMAIL), email)
            self._input(self.element(self.PASSWORD), password)
            self.click(self.element(self.SUBMIT))

    @allure.step("Выйти из личного кабинета")
    def logout(self):
        self._open_account_menu(self.LOGOUT_LINK)

    def heading_text(self, expected):
        return self.wait_text(self.HEADING, expected)

    def account_heading_text(self, expected):
        return self.wait_text(self.ACCOUNT_HEADING, expected)
