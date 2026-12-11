import logging
import re
from pathlib import Path

import allure
import pytest
from selenium import webdriver

from page_object.admin_page import AdminPage
from page_object.auth_page import AuthPage

LOGS_DIR = Path(__file__).parent / "logs"


def pytest_addoption(parser):
    parser.addoption(
        "--browser",
        default="chrome",
        choices=["chrome", "firefox", "edge"],
        help="Браузер для тестов",
    )
    parser.addoption(
        "--headless",
        action="store_true",  # флаг: есть в командной строке, значит True
        help="Запуск без окна браузера",
    )
    parser.addoption(
        "--base_url",
        default="http://localhost:8081",
        help="Адрес магазина OpenCart",
    )
    parser.addoption(
        "--admin_user",
        default="admin",
        help="Логин администратора магазина",
    )
    parser.addoption(
        "--admin_password",
        default="admin",
        help="Пароль администратора магазина",
    )
    parser.addoption(
        "--log_level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Уровень логирования в файлы logs/",
    )
    parser.addoption(
        "--remote",
        action="store_true",
        help="Запуск не локально, а в Selenium Grid или Selenoid",
    )
    parser.addoption(
        "--executor",
        default="localhost",
        help="Адрес Selenium Grid или Selenoid (порт 4444), нужен вместе с --remote",
    )
    parser.addoption(
        "--bv",
        default=None,
        help="Версия браузера для удалённого запуска",
    )


def _make_options(browser_name, headless):
    if browser_name == "chrome":
        options = webdriver.ChromeOptions()
        if headless:
            options.add_argument("--headless=new")
    elif browser_name == "firefox":
        options = webdriver.FirefoxOptions()
        if headless:
            options.add_argument("-headless")
    else:
        options = webdriver.EdgeOptions()
        if headless:
            options.add_argument("--headless=new")
    return options


@pytest.fixture
def logger(request):
    """Свой лог-файл на каждый тест: logs/<имя теста>.log."""
    LOGS_DIR.mkdir(exist_ok=True)
    # В имени параметризованного теста бывают скобки и символы, неудобные для файла
    safe_name = re.sub(r"[^\w.-]+", "_", request.node.name)

    handler = logging.FileHandler(LOGS_DIR / f"{safe_name}.log", encoding="utf-8")
    handler.setFormatter(
        logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
    )
    log = logging.getLogger(f"opencart.{safe_name}")
    log.setLevel(request.config.getoption("--log_level"))
    log.addHandler(handler)

    log.info("===> Тест %s начался", request.node.name)
    yield log
    log.info("===> Тест %s закончился", request.node.name)

    log.removeHandler(handler)
    handler.close()


@pytest.fixture
def browser(request, logger):
    browser_name = request.config.getoption("--browser")
    headless = request.config.getoption("--headless")
    base_url = request.config.getoption("--base_url")
    remote = request.config.getoption("--remote")
    executor = request.config.getoption("--executor")
    version = request.config.getoption("--bv")

    options = _make_options(browser_name, headless)

    # Драйверы локального запуска скачивает сам Selenium (Selenium Manager)
    if remote:
        if version:
            options.set_capability("browserVersion", version)
        driver = webdriver.Remote(
            command_executor=f"http://{executor}:4444/wd/hub", options=options
        )
    elif browser_name == "chrome":
        driver = webdriver.Chrome(options=options)
    elif browser_name == "firefox":
        driver = webdriver.Firefox(options=options)
    else:
        driver = webdriver.Edge(options=options)

    # Одинаковый размер окна, иначе в маленьком окне меню магазина сворачивается
    driver.set_window_size(1920, 1080)
    driver.base_url = base_url
    driver.logger = logger
    request.node.driver = driver  # чтобы хук ниже мог достать браузер упавшего теста

    logger.info("Браузер %s запущен (remote=%s, headless=%s)", browser_name, remote, headless)
    yield driver

    driver.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Если тест упал: пишем причину в лог и прикладываем скриншот к отчёту Allure."""
    outcome = yield
    report = outcome.get_result()
    if report.when != "call" or not report.failed:
        return

    driver = getattr(item, "driver", None)
    if driver is None:
        return

    driver.logger.error("Тест упал: %s", call.excinfo.exconly() if call.excinfo else "")
    try:
        allure.attach(
            driver.get_screenshot_as_png(),
            name="Скриншот",
            attachment_type=allure.attachment_type.PNG,
        )
    except Exception as exc:  # браузер к этому моменту мог уже закрыться
        driver.logger.error("Не удалось сделать скриншот: %s", exc)


@pytest.fixture
def admin_credentials(request):
    return (
        request.config.getoption("--admin_user"),
        request.config.getoption("--admin_password"),
    )


@pytest.fixture
def admin_browser(browser, admin_credentials):
    """Браузер, в котором уже выполнен вход в админку."""
    auth_page = AuthPage(browser)
    admin_page = AdminPage(browser)

    auth_page.open(AuthPage.PATH)
    auth_page.login(*admin_credentials)

    heading = admin_page.heading_text("Dashboard")
    assert "Dashboard" in heading, (
        "Не удалось войти в админку, проверь --admin_user и --admin_password"
    )
    admin_page.close_security_notification()
    return browser
