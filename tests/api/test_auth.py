import allure
import pytest
import logging
from config import settings
from utils import get_random_string

pytestmark = pytest.mark.api


@allure.epic("API тесты")
@allure.feature("Аутентификация")
class TestAuth:
    logger = logging.getLogger(__name__)

    @allure.story("Создание токена")
    @allure.title("Успешное получение auth_token")
    def test_create_token_success(self, api_client):
        self.logger.info("ТЕСТ: Успешное получение auth_token")

        username, password = settings.get_api_creds()

        response = api_client.create_token(username=username, password=password)

        assert response.status_code == 200

        body = response.json()

        assert "token" in body

        assert isinstance(body["token"], str)
        assert len(body["token"]) > 0

        self.logger.info("Токен валиден")

    @allure.story("Создание токена")
    @allure.title("Ошибка авторизации при неверных данных: {invalid_fields}")
    @pytest.mark.parametrize(
        "invalid_fields",
        [
            ("username",),
            ("password",),
            ("username", "password"),
        ],
        ids=["invalid_username", "invalid_password", "invalid_both"],
    )
    def test_create_token_with_invalid_credentials(self, api_client, invalid_fields):
        self.logger.info(f"Ошибка авторизации при неверных данных: {invalid_fields}")

        username, password = settings.get_api_creds()
        payload = {"username": username, "password": password}

        for field in invalid_fields:
            payload[field] = get_random_string()

        response = api_client.create_token(**payload)

        assert response.status_code == 200
        body = response.json()

        has_token = "token" in body
        assert not has_token, "При некорректных данных авторизации получен токен"
        assert body.get("reason") == "Bad credentials"

    @allure.story("Создание токена")
    @allure.title("Ошибка авторизации при пустом поле {field_name}")
    @pytest.mark.parametrize("field_name", ["username", "password"])
    def test_create_token_with_empty_required_field(self, api_client, field_name):
        self.logger.info(f"Ошибка авторизации при пустом поле {field_name}")

        username, password = settings.get_api_creds()
        payload = {"username": username, "password": password}
        payload[field_name] = ""
        response = api_client.create_token(**payload)

        assert response.status_code == 200

        body = response.json()

        has_token = "token" in body
        assert not has_token, "При некорректных данных авторизации получен токен"
        assert body.get("reason") == "Bad credentials"
