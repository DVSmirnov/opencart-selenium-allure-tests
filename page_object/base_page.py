from urllib.parse import urljoin

import allure
from selenium.common.exceptions import TimeoutException
from selenium.webdriver import ActionChains
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait

TIMEOUT = 10  # секунд на ожидание элемента


class BasePage:
    def __init__(self, driver):
        self.driver = driver
        self.logger = driver.logger

    @allure.step("Открыть страницу {path}")
    def open(self, path=""):
        """Открывает страницу магазина: base_url + путь, без двойных слэшей."""
        base = self.driver.base_url.rstrip("/") + "/"
        url = urljoin(base, path.lstrip("/"))
        self.logger.info("Opening url: %s", url)
        self.driver.get(url)

    def click(self, element):
        ActionChains(self.driver).move_to_element(element).pause(0.1).click().perform()

    def _input(self, element, value):
        # Введённое значение намеренно не пишем ни в лог, ни в отчёт: это может быть пароль
        self.click(element)
        element.clear()
        element.send_keys(value)

    @allure.step("Найти видимый элемент {locator}")
    def element(self, locator: tuple):
        """Ждёт, пока элемент станет видимым, и возвращает его."""
        self.logger.info("Waiting for element: %s", locator)
        try:
            return WebDriverWait(self.driver, TIMEOUT).until(
                EC.visibility_of_element_located(locator)
            )
        except TimeoutException:
            message = (
                f"Элемент {locator} не появился за {TIMEOUT} с "
                f"на странице {self.driver.current_url}"
            )
            self.logger.error(message)
            raise AssertionError(message) from None

    @allure.step("Найти видимые элементы {locator}")
    def elements(self, locator: tuple):
        """Ждёт, пока элементы станут видимыми, и возвращает их список."""
        self.logger.info("Waiting for elements: %s", locator)
        try:
            return WebDriverWait(self.driver, TIMEOUT).until(
                EC.visibility_of_all_elements_located(locator)
            )
        except TimeoutException:
            message = (
                f"Элементы {locator} не появились за {TIMEOUT} с "
                f"на странице {self.driver.current_url}"
            )
            self.logger.error(message)
            raise AssertionError(message) from None

    @allure.step("Дождаться текста «{expected}» в элементе {locator}")
    def wait_text(self, locator: tuple, expected: str):
        """Ждёт, пока в элементе появится ожидаемый текст, и возвращает фактический текст.

        Если текст не появился, ошибки здесь нет: возвращается то, что есть на странице,
        чтобы assert в тесте показал реальное значение.
        """
        try:
            WebDriverWait(self.driver, TIMEOUT).until(
                EC.text_to_be_present_in_element(locator, expected)
            )
        except TimeoutException:
            pass
        return self.element(locator).text

    @allure.step("Подтвердить окно браузера")
    def accept_alert(self):
        """Ждёт окно подтверждения браузера и нажимает OK."""
        try:
            WebDriverWait(self.driver, TIMEOUT).until(EC.alert_is_present()).accept()
        except TimeoutException:
            message = "Окно подтверждения не появилось"
            self.logger.error(message)
            raise AssertionError(message) from None
