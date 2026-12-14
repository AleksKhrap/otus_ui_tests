from selenium.webdriver.common.by import By
from .base_page import BasePage
from selenium.webdriver.common.action_chains import ActionChains
from utils import get_prices
import allure


class HomePage(BasePage):
    LOGO = (By.XPATH, '//*[@id="_desktop_logo"]')
    CLOTHES_BTN = (By.XPATH, '//li[@id="category-3"]')
    CLOTHES_FOR_MEN_BTN = (By.XPATH, '//li[@id="category-4"]')
    SIGN_IN = (By.XPATH, '//div[@id="_desktop_user_info"]')
    CART = (By.XPATH, '//div[@id="_desktop_cart"]')

    PRODUCTS = (By.XPATH, '//*[contains(@class, "js-product-miniature")]')
    PRODUCT_NAME = (By.CSS_SELECTOR, "#product #main h1")
    ADD_TO_CART_BTN = (By.XPATH, '//button[@data-button-action="add-to-cart"]')
    CLOSE_BUTTON = (By.XPATH, '//*[@id="blockcart-modal"]//button[@class="close"]')
    CART_PRODUCT_NAMES = (By.CSS_SELECTOR, ".cart-item .product-line-info a.label")

    MODAL_LABEL = (By.XPATH, '//*[@id="myModalLabel"]')

    @allure.step("Проверка видимости элементов главной страницы")
    def assert_page_elements_is_visible(self):
        self.logger.info("Проверка видимости элементов главной страницы")

        self.assert_element_visible(self.LOGO)

        clothes_button = self.get_visible_element(self.CLOTHES_BTN)
        ActionChains(self.browser).move_to_element(clothes_button).perform()
        self.assert_element_visible(self.CLOTHES_FOR_MEN_BTN)

        self.assert_element_visible(self.SIGN_IN)
        self.assert_element_visible(self.CART)

        self.logger.info("Все элементы главной страницы видимы")

    @allure.step("Открытие страницы случайного товара")
    def open_product_page(self) -> str:
        self.logger.info("Открытие страницы случайного товара")

        all_products = self.find_all_elements(self.PRODUCTS)
        assert all_products, "Товары не найдены на главной странице"

        self.click_on_random_element(all_products)
        product_name = self.get_visible_element(self.PRODUCT_NAME).text.strip()
        assert product_name, "На странице товара отсутствует название"

        self.logger.info(f"Выбран товар: {product_name}")
        return product_name

    @allure.step("Добавление товара в корзину")
    def add_to_cart(self):
        self.logger.info("Добавление товара в корзину")

        self.get_visible_element(self.ADD_TO_CART_BTN).click()
        self.get_visible_element(self.CLOSE_BUTTON).click()

        self.logger.info("Товар добавлен в корзину")

    @allure.step("Проверка наличия товара в корзине: {product_name}")
    def check_cart(self, product_name: str):
        self.logger.info(f"Проверка наличия товара в корзине: {product_name}")

        self.assert_element_invisible(self.MODAL_LABEL)
        self.get_visible_element(self.CART).click()

        self.assert_element_visible(self.CART_PRODUCT_NAMES)
        product_names = self.get_all_element_values(self.CART_PRODUCT_NAMES)
        self.logger.debug(f"Товары в корзине: {product_names}")

        expected_name = product_name.lower().split()
        normalized_names = [name.lower().split() for name in product_names]
        assert expected_name in normalized_names, (
            f"Товар {product_name!r} отсутствует в корзине. Найдены товары: {product_names}"
        )

        self.logger.info("Корзина проверена успешно")

    @allure.step("Проверка изменения цен при смене валюты")
    def check_prices(self):
        self.logger.info("Проверка изменения цен при смене валюты")

        initial_price_list, new_price_list = get_prices(self)

        self.logger.debug(f"Цены до смены валюты: {initial_price_list}")
        self.logger.debug(f"Цены после смены валюты: {new_price_list}")

        assert initial_price_list != new_price_list

        self.logger.info("Цены успешно изменились")
