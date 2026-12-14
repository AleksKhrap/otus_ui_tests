import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).with_name(".env"))


class Settings:
    ADMIN_EMAIL = os.getenv("ADMIN_EMAIL")
    ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD")

    API_USER = os.getenv("API_USER")
    API_PASSWORD = os.getenv("API_PASSWORD")

    FAILURE_ID: int = 999999999

    def get_admin_creds(self) -> tuple[str, str]:
        if not self.ADMIN_EMAIL or not self.ADMIN_PASSWORD:
            raise ValueError("Для входа в админку задайте ADMIN_EMAIL и ADMIN_PASSWORD")

        return self.ADMIN_EMAIL, self.ADMIN_PASSWORD

    def get_api_creds(self) -> tuple[str, str]:
        if not self.API_USER or not self.API_PASSWORD:
            raise ValueError("Для авторизации в API задайте API_USER и API_PASSWORD")

        return self.API_USER, self.API_PASSWORD


settings = Settings()
