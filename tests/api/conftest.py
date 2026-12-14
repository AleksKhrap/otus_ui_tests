import allure
import pytest
from functools import partial
from api_core.client import ApiContext, BookerClient
from config import settings
from utils import get_random_string
import logging
from datetime import datetime
from logger_config import setup_logging


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    if report.when == "call" and report.failed and "api_context" in item.funcargs:
        context: ApiContext = item.funcargs["api_context"]
        context.attach()


@pytest.fixture()
def api_context() -> ApiContext:
    return ApiContext()


@pytest.fixture()
def api_client(request: pytest.FixtureRequest, api_context: ApiContext) -> BookerClient:
    client = BookerClient(
        base_url=request.config.getoption("--api-url"),
        context=api_context,
    )
    yield client
    client.close()


@pytest.fixture(scope="session")
def auth_token(request: pytest.FixtureRequest) -> str:
    username, password = settings.get_api_creds()
    context = ApiContext()
    client = BookerClient(base_url=request.config.getoption("--api-url"), context=context)

    try:
        response = client.create_token(username=username, password=password)
        assert response.status_code == 200, (
            f"Ожидался статус 200, получен {response.status_code}"
        )

        token = response.json().get("token")
        assert token, "В ответе отсутствует токен авторизации"
        return token
    finally:
        client.close()


@pytest.fixture()
@allure.step("Подготовка тестового payload для booking")
def booking_payload() -> dict:
    return {
        "firstname": get_random_string(6),
        "lastname": get_random_string(8),
        "totalprice": 150,
        "depositpaid": True,
        "bookingdates": {
            "checkin": "2026-04-01",
            "checkout": "2026-04-10",
        },
        "additionalneeds": "Breakfast"
    }


@pytest.fixture()
def create_booking_factory(request: pytest.FixtureRequest, api_client: BookerClient, auth_token: str):
    logger = logging.getLogger("fixtures")

    def cleanup(booking_id: int):
        with allure.step(f"Удаление тестового бронирования с ID {booking_id}"):
            logger.info(f"Удаление бронирования с ID {booking_id}")
            response = api_client.delete_booking(booking_id=booking_id, token=auth_token)
            assert response.status_code == 201, (
                f"Не удалось удалить бронирование с ID {booking_id}. "
                f"Ожидался статус 201, получен {response.status_code}"
            )

    def create(payload: dict):
        with allure.step("Создание тестового бронирования"):
            response = api_client.add_booking(payload)
            if response.status_code in (200, 201):
                booking_id = response.json().get("bookingid")
                assert type(booking_id) is int, "В ответе отсутствует корректный bookingid"
                request.addfinalizer(partial(cleanup, booking_id))
                logger.info(f"Создано бронирование с ID {booking_id}")
            return response

    return create


@pytest.fixture()
def create_booking(create_booking_factory, booking_payload: dict) -> dict:
    response = create_booking_factory(booking_payload)
    assert response.status_code == 200, response.text
    body = response.json()
    return {"bookingid": body["bookingid"], "booking": body["booking"]}


@pytest.fixture()
@allure.step("Подготовка payload без additionalneeds")
def booking_without_additionalneeds(booking_payload: dict) -> dict:
    payload = {**booking_payload}
    payload.pop("additionalneeds")
    return payload
