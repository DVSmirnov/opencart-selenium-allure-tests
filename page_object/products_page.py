import allure
from selenium.webdriver.common.by import By

from page_object.base_page import BasePage


class ProductPage(BasePage):
    PRODUCT_NAME = (By.ID, "input-name1")
    META_TAG_TITLE = (By.ID, "input-meta-title1")
    DESCRIPTION = (By.CLASS_NAME, "note-editable")
    TAB_DATA = (By.XPATH, ".//*[@class='nav nav-tabs']/li/a[text()='Data']")
    MODEL = (By.ID, "input-model")
    BUTTON_SAVE = (By.CSS_SELECTOR, ".fa.fa-save")

    @allure.step("Заполнить и сохранить новый товар {product_name}")
    def add_new_item(self, product_name, meta_tag_title, description, model):
        self._input(self.element(self.PRODUCT_NAME), product_name)
        self._input(self.element(self.META_TAG_TITLE), meta_tag_title)
        self._input(self.element(self.DESCRIPTION), description)
        self.click(self.element(self.TAB_DATA))
        self._input(self.element(self.MODEL), model)
        self.click(self.element(self.BUTTON_SAVE))
