from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from .base_page import BasePage
from utils import get_random_price
from config import settings
import allure


class AdminPage(BasePage):
    EMAIL = (By.XPATH, '//input[@id="email"]')
    PASSWORD = (By.XPATH, '//input[@id="passwd"]')
    SUBMIT_BUTTON = (By.XPATH, '//button[@id="submit_login"]')
    FORGOTTEN_PASSWORD = (By.XPATH, '//a[@id="forgot-password-link"]')
    STAY_LOGGED_IN = (By.XPATH, '//input[@id="stay_logged_in"]/..')

    EMPLOYEE_ICON = (By.XPATH, '//*[@id="employee_infos"]')
    SIGN_OUT = (By.XPATH, '//*[@id="header_logout"]')

    CATALOG_MENU = (By.XPATH, '//*[@id="subtab-AdminCatalog"]')
    PRODUCTS_SUBMENU = (By.XPATH, '//*[@id="subtab-AdminProducts"]')
    ADD_NEW_PRODUCT_BTN = (By.XPATH, '//*[@id="page-header-desc-configuration-add"]')

    MODAL_FRAME = (By.ID, "modal-create-product")
    IFRAME = (By.XPATH, '//iframe[@name="modal-create-product-iframe"]')
    ADD_PRODUCT_MODAL_BTN = (By.XPATH, '//*[@id="create_product_create"]')
    PRODUCT_NAME = (By.XPATH, '//*[@id="product_header_name_1"]')
    PRICING = (By.XPATH, '//*[@id="product_pricing-tab-nav"]')
    RETAIL_PRICE = (By.XPATH, '//*[@id="product_pricing_retail_price_price_tax_excluded"]')
    RESULT_RETAIL_PRICE = (By.XPATH, '//*[@id="product_pricing_retail_price_price_tax_included"]')
    COST_PRICE = (By.XPATH, '//*[@id="product_pricing_wholesale_price"]')

    SAVE_BUTTON = (By.XPATH, '//button[@id="product_footer_save"]')

    SUCCESSFUL_ALERT = (By.XPATH, '//*[@class="alert alert-success d-print-none"]')

    PRODUCT_TABLE = (By.ID, "product_grid_table")
    NAME_FILTER = (By.CSS_SELECTOR, '#product_grid_table thead [data-column-id="name"] input')
    SEARCH_BUTTON = (By.CSS_SELECTOR, '#product_grid_table thead button[type="submit"]')
    SINGLE_RESULT = '#product_grid_table[data-total="1"] tbody > tr:only-child'
    PRODUCT_NAME_CELL = (By.CSS_SELECTOR, f"{SINGLE_RESULT} td.column-name")
    ADDITIONAL_ACTIONS = (By.CSS_SELECTOR, f"{SINGLE_RESULT} .btn-group-action .dropdown-toggle")
    DELETE_BUTTON = (By.CSS_SELECTOR, f'{SINGLE_RESULT} a[data-title="Delete selection"]')
    MODAL_DELETE_BUTTON = (By.XPATH, '//button[@class="btn btn-danger btn-lg btn-confirm-submit"]')

    @allure.step("Проверка видимости формы логина")
    def assert_login_form_is_visible(self):
        self.logger.info("Проверка видимости формы логина")

        self.assert_element_visible(self.EMAIL)
        self.assert_element_visible(self.PASSWORD)
        self.assert_element_visible(self.SUBMIT_BUTTON)
        self.assert_element_visible(self.FORGOTTEN_PASSWORD)
        self.assert_element_visible(self.STAY_LOGGED_IN)

        self.logger.info("Форма логина видна")

    @allure.step("Ввод email: {email}")
    def input_email(self, email):
        self.logger.info(f"Ввод email: {email}")
        email_field = self.get_visible_element(self.EMAIL)
        self.clear_and_send_keys(email_field, email)

    @allure.step("Ввод пароля")
    def input_password(self, password):
        self.logger.info("Ввод пароля")
        password_field = self.get_visible_element(self.PASSWORD)
        self.clear_and_send_keys(password_field, password)

    @allure.step("Отправка формы логина")
    def submit_login(self):
        self.logger.info("Отправка формы логина")
        self.get_visible_element(self.SUBMIT_BUTTON).click()

    @allure.step("Проверка видимости панели администратора")
    def assert_admin_panel_visible(self):
        self.logger.info("Проверка видимости панели администратора")
        self.assert_element_visible(self.EMPLOYEE_ICON, timeout=30)

    @allure.step("Вход в админ-панель")
    def login_to_admin_panel(self):
        self.logger.info("Вход в админ-панель")

        email, password = settings.get_admin_creds()

        self.input_email(email)
        self.input_password(password)
        self.submit_login()

        self.assert_admin_panel_visible()

        self.logger.info("Успешный вход в админку")

    @allure.step("Открытие страницы товаров")
    def open_products_page(self):
        self.logger.info("Открытие страницы товаров")

        if not any(link.is_displayed() for link in self.find_all_elements(self.PRODUCTS_SUBMENU)):
            self.expand_catalog_menu()
        self.open_admin_products_page()
        self.get_visible_element(self.PRODUCT_TABLE)

        self.logger.info("Страница товаров открыта")

    @allure.step("Выход из админки")
    def logout(self):
        self.logger.info("Выход из админки")

        self.get_visible_element(self.EMPLOYEE_ICON).click()
        self.get_visible_element(self.SIGN_OUT).click()

        self.logger.info("Выход выполнен")

    @allure.step("Разворот меню каталога")
    def expand_catalog_menu(self):
        self.logger.info("Разворот меню каталога")
        self.get_visible_element(self.CATALOG_MENU, timeout=30).click()

    @allure.step("Открытие раздела товаров в админке")
    def open_admin_products_page(self):
        self.logger.info("Открытие раздела товаров")
        self.get_visible_element(self.PRODUCTS_SUBMENU).click()

    @allure.step("Переключение на модальное окно товара")
    def switch_to_product_modal(self):
        self.logger.info("Переключение на модальное окно")

        self.assert_element_visible(self.MODAL_FRAME)

        iframe = self.get_visible_element(self.IFRAME)
        self.browser.switch_to.frame(iframe)

        self.logger.debug("Переключились в iframe")

    @allure.step("Поиск товара по названию: {product_name}")
    def search_product(self, product_name: str) -> bool:
        if not product_name.strip():
            raise ValueError("Название товара не должно быть пустым")

        self.open_products_page()
        table = self.get_visible_element(self.PRODUCT_TABLE)
        self.clear_and_send_keys(self.get_visible_element(self.NAME_FILTER), product_name)
        self.get_visible_element(self.SEARCH_BUTTON).click()
        self._get_wait(15).until(EC.staleness_of(table))

        table = self.get_visible_element(self.PRODUCT_TABLE, timeout=15)
        if self.get_visible_element(self.NAME_FILTER).get_attribute("value") != product_name:
            raise AssertionError(f"Фильтр по названию {product_name!r} не применился")
        total = int(table.get_attribute("data-total"))
        if total == 0:
            return False
        if total != 1:
            raise AssertionError(f"По названию {product_name!r} найдено товаров: {total}")

        actual_name = self.get_visible_element(self.PRODUCT_NAME_CELL).text.strip()
        if actual_name != product_name:
            raise AssertionError(f"Ожидался товар {product_name!r}, найден {actual_name!r}")
        return True

    @allure.step("Проверка наличия товара: {product_name}")
    def assert_product_exists(self, product_name: str):
        if not self.search_product(product_name):
            raise AssertionError(f"Товар {product_name!r} не найден")

    @allure.step("Проверка отсутствия товара: {product_name}")
    def assert_product_not_exists(self, product_name: str):
        assert not self.search_product(product_name), f"Товар {product_name!r} остался в каталоге"

    @allure.step("Добавление нового товара")
    def add_new_product(self, product_name: str):
        self.logger.info("Начало создания нового товара")

        self.get_visible_element(self.ADD_NEW_PRODUCT_BTN).click()

        self.switch_to_product_modal()
        add_button = self.get_visible_element(self.ADD_PRODUCT_MODAL_BTN, timeout=15)
        add_button.click()

        self.assert_element_invisible(self.ADD_PRODUCT_MODAL_BTN, timeout=15)
        self.browser.switch_to.default_content()

        with allure.step("Заполнение названия товара"):
            product_name_field = self.get_visible_element(self.PRODUCT_NAME, timeout=30)
            self.clear_and_send_keys(product_name_field, product_name)

            self.logger.debug(f"Название: {product_name}")

        with allure.step("Заполнение цены товара"):
            self.get_visible_element(self.PRICING).click()
            rt_price = self.get_visible_element(self.RETAIL_PRICE)
            retail_price_value = get_random_price()
            self.clear_and_send_keys(rt_price, retail_price_value)

            self.logger.debug(f"Цена: {retail_price_value}")

        with allure.step("Проверка рассчитанной цены"):
            product_name_field.click()
            result_rt_price = self.get_visible_element(self.RESULT_RETAIL_PRICE)
            result_rt_price_value = result_rt_price.get_attribute('value')
            assert retail_price_value == round(float(result_rt_price_value), 2), \
                f"{retail_price_value} != {result_rt_price_value}"

            self.logger.debug(f"Цена подтверждена: {result_rt_price_value}")

        with allure.step("Заполнение себестоимости"):
            cost_price = self.get_visible_element(self.COST_PRICE)
            cost_price_value = retail_price_value - get_random_price(max_price=10)
            self.clear_and_send_keys(cost_price, cost_price_value)

            self.logger.debug(f"Себестоимость: {cost_price_value}")

        self.get_visible_element(self.SAVE_BUTTON).click()

        self.assert_element_visible(self.SUCCESSFUL_ALERT)

        self.logger.info("Товар успешно создан")

    @allure.step("Подтверждение удаления товара")
    def _confirm_product_deletion(self):
        table = self.get_visible_element(self.PRODUCT_TABLE)
        self.get_visible_element(self.ADDITIONAL_ACTIONS).click()

        delete_button = self.get_visible_element(self.DELETE_BUTTON)
        self._get_wait(5).until(EC.element_to_be_clickable(delete_button)).click()
        self.get_visible_element(self.MODAL_DELETE_BUTTON).click()
        self._get_wait(15).until(EC.staleness_of(table))

        self.assert_element_visible(self.SUCCESSFUL_ALERT)

    @allure.step("Удаление товара: {product_name}")
    def delete_product(self, product_name: str):
        self.assert_product_exists(product_name)
        self._confirm_product_deletion()
        self.logger.info("Подтверждено удаление товара %s", product_name)

    @allure.step("Очистка тестового товара: {product_name}")
    def delete_product_if_exists(self, product_name: str):
        if self.search_product(product_name):
            self._confirm_product_deletion()
            self.assert_product_not_exists(product_name)
