from collections.abc import Iterator

import pytest

from pages.admin_page import AdminPage
from utils import get_random_string


@pytest.fixture()
def product_name(admin_page: AdminPage) -> Iterator[str]:
    name = f"Test product {get_random_string()}"
    yield name
    admin_page.delete_product_if_exists(name)


@pytest.fixture()
def created_product(admin_page: AdminPage, product_name: str) -> str:
    admin_page.login_to_admin_panel()
    admin_page.open_products_page()
    admin_page.add_new_product(product_name)
    return product_name
