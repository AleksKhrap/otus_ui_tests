import allure
import pytest
import logging

pytestmark = pytest.mark.api


@allure.epic("API тесты")
@allure.feature("Создание бронирования")
class TestBookingCreate:
    logger = logging.getLogger(__name__)

    @allure.story("Создание бронирования")
    @allure.title("Создание нового бронирования")
    def test_create_booking_success(self, create_booking_factory, booking_payload):
        self.logger.info("Создание нового бронирования")

        response = create_booking_factory(booking_payload)

        assert response.status_code == 200

        body = response.json()
        assert body["booking"] == booking_payload

    @allure.story("Создание бронирования")
    @allure.title("Создание бронирования без additionalneeds")
    def test_create_booking_without_additionalneeds(self, create_booking_factory, booking_without_additionalneeds):
        self.logger.info("Создание бронирования без additionalneeds")
        response = create_booking_factory(booking_without_additionalneeds)

        assert response.status_code == 200

        body = response.json()

        assert body["booking"]["firstname"] == booking_without_additionalneeds["firstname"]
        assert "additionalneeds" not in body["booking"]

    @allure.story("Создание бронирования")
    @allure.title("Создание бронирования с depositpaid={depositpaid}")
    @pytest.mark.parametrize("depositpaid", [True, False])
    def test_create_booking_with_different_deposit_flags(self, create_booking_factory, booking_payload, depositpaid):
        self.logger.info("Создание бронирования с depositpaid=%s", depositpaid)
        payload = {**booking_payload, "depositpaid": depositpaid}

        response = create_booking_factory(payload)

        assert response.status_code == 200

        body = response.json()

        assert body["booking"]["depositpaid"] is depositpaid
