import allure

from page_object.admin_page import AdminPage
from page_object.auth_page import AuthPage
from page_object.products_page import ProductPage
from test_data.generators import new_product

pytestmark = allure.feature("Админка")


@allure.title("Авторизация в админку")
def test_login_to_admin(browser, admin_credentials):
    auth_page = AuthPage(browser)
    admin_page = AdminPage(browser)

    auth_page.open(AuthPage.PATH)
    auth_page.login(*admin_credentials)

    assert "Dashboard" in admin_page.heading_text("Dashboard")


@allure.title("Открытие формы нового товара")
def test_open_product_form(admin_browser):
    admin_page = AdminPage(admin_browser)

    admin_page.open_product_form()

    assert "Add Product" in admin_page.panel_title("Add Product")


@allure.title("Добавление нового товара")
def test_add_new_product(admin_browser):
    admin_page = AdminPage(admin_browser)
    product_page = ProductPage(admin_browser)

    admin_page.open_product_form()
    product_page.add_new_item(**new_product())

    assert "Success" in admin_page.success_message()


@allure.title("Удаление добавленного товара")
def test_remove_added_product(admin_browser):
    admin_page = AdminPage(admin_browser)
    product_page = ProductPage(admin_browser)
    product = new_product()
    name = product["product_name"]

    # Сначала создаём свой товар, чтобы тест не зависел от других тестов
    admin_page.open_product_form()
    product_page.add_new_item(**product)
    assert "Success" in admin_page.success_message()

    admin_page.open_filtered_product_list(name)
    assert admin_page.product_in_list(name)

    admin_page.select_product(name)
    admin_page.delete_selected()

    assert "Success" in admin_page.success_message()
    assert not admin_page.product_in_list(name)
