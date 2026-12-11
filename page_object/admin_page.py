from urllib.parse import parse_qs, quote, urlparse

import allure
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait

from page_object.base_page import TIMEOUT, BasePage


class AdminPage(BasePage):
    HEADING = (By.CSS_SELECTOR, "#content .page-header h1")
    PANEL_TITLE = (By.CSS_SELECTOR, "#content .panel-title")
    SUCCESS_ALERT = (By.CSS_SELECTOR, ".alert-success")

    OPEN_MODAL = (By.CSS_SELECTOR, ".modal.in")
    MODAL_CLOSE = (By.CSS_SELECTOR, ".modal.in button.close")

    CATALOG = (By.CSS_SELECTOR, ".fa.fa-tags.fw")
    PRODUCTS = (By.XPATH, ".//a[text()='Products']")
    ADD_BUTTON = (By.CSS_SELECTOR, ".fa.fa-plus")
    DELETE_BUTTON = (By.CSS_SELECTOR, ".fa.fa-trash-o")

    def heading_text(self, expected):
        return self.wait_text(self.HEADING, expected)

    def panel_title(self, expected):
        return self.wait_text(self.PANEL_TITLE, expected)

    def success_message(self):
        return self.element(self.SUCCESS_ALERT).text

    @allure.step("Закрыть окно «Important Security Notification», если оно появилось")
    def close_security_notification(self):
        """Окно всплывает на главной странице админки и перекрывает меню."""
        try:
            WebDriverWait(self.driver, 3).until(
                EC.visibility_of_element_located(self.MODAL_CLOSE)
            ).click()
        except TimeoutException:
            return
        WebDriverWait(self.driver, TIMEOUT).until(
            EC.invisibility_of_element_located(self.OPEN_MODAL)
        )

    @allure.step("Открыть список товаров через меню Catalog")
    def open_product_list(self):
        self.element(self.CATALOG).click()
        self.element(self.PRODUCTS).click()

    @allure.step("Открыть форму нового товара")
    def open_product_form(self):
        self.open_product_list()
        self.element(self.ADD_BUTTON).click()

    @allure.step("Открыть список товаров, отфильтрованный по названию {product_name}")
    def open_filtered_product_list(self, product_name):
        """user_token берём из текущего адреса."""
        query = parse_qs(urlparse(self.driver.current_url).query)
        token = query.get("user_token", [None])[0]
        assert token, f"В адресе нет user_token: {self.driver.current_url}"
        self.open(
            f"admin/index.php?route=catalog/product"
            f"&user_token={token}&filter_name={quote(product_name)}"
        )

    @staticmethod
    def _product_row(product_name):
        return f".//tbody/tr[td[normalize-space()='{product_name}']]"

    def product_in_list(self, product_name):
        return bool(self.driver.find_elements(By.XPATH, self._product_row(product_name)))

    @allure.step("Выбрать товар {product_name} в списке")
    def select_product(self, product_name):
        checkbox = (By.XPATH, self._product_row(product_name) + "//input[@type='checkbox']")
        self.click(self.element(checkbox))

    @allure.step("Удалить выбранные товары")
    def delete_selected(self):
        self.element(self.DELETE_BUTTON).click()
        self.accept_alert()
