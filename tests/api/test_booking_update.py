import allure
import pytest
import logging
import data.booking_update_data as data

pytestmark = pytest.mark.api


@allure.epic("API тесты")
@allure.feature("Обновление бронирования")
class TestBookingUpdate:
    logger = logging.getLogger(__name__)

    @allure.story("Обновление бронирования")
    @allure.title("Полное обновление бронирования")
    def test_update_booking_success(self, api_client, create_booking, auth_token):
        self.logger.info("Полное обновление бронирования")

        updated_payload = data.UPDATED_PAYLOAD

        booking_id = create_booking["bookingid"]
        self.logger.info("Обновление бронирования ID %s", booking_id)

        response = api_client.update_booking(booking_id, updated_payload, token=auth_token)

        assert response.status_code == 200
        assert response.json() == updated_payload

        self.logger.info("Бронирование обновлено")

        get_response = api_client.get_booking(create_booking["bookingid"])
        assert get_response.status_code == 200
        assert get_response.json() == updated_payload

    @allure.story("Обновление бронирования")
    @allure.title("Частичное обновление бронирования: {param_id}")
    @pytest.mark.parametrize(
        "patch_payload",
        [data.PATCHED_NAME, data.ADDITIONAL_DINNER],
        ids=["firstname", "additionalneeds"],
    )
    def test_partial_update_booking_success(self, api_client, create_booking, auth_token, patch_payload):
        booking_id = create_booking["bookingid"]
        expected_booking = create_booking["booking"] | patch_payload
        self.logger.info(f"Частичное обновление бронирования ID {booking_id}")

        response = api_client.partial_update_booking(booking_id, patch_payload, token=auth_token)

        assert response.status_code == 200
        assert response.json() == expected_booking

        get_response = api_client.get_booking(booking_id)
        assert get_response.status_code == 200
        assert get_response.json() == expected_booking

    @allure.story("Обновление бронирования")
    @allure.title("Полное обновление без токена запрещено")
    def test_update_booking_without_token_returns_403(self, api_client, create_booking):
        self.logger.info("Полное обновление без токена")

        response = api_client.update_booking(
            create_booking["bookingid"],
            create_booking["booking"],
            token=None
        )

        assert response.status_code == 403

    @allure.story("Обновление бронирования")
    @allure.title("Частичное обновление без токена запрещено")
    def test_partial_update_booking_without_token_returns_403(self, api_client, create_booking):
        self.logger.info("Частичное обновление без токена")

        response = api_client.partial_update_booking(
            create_booking["bookingid"],
            data.FIRSTNAME_NO_AUTH,
            token=None
        )

        assert response.status_code == 403
