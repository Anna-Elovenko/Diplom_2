import requests
import allure
import pytest
from data.user_data import get_valid_user
from data.endpoints import BASE_URL, AuthEndpoints
from data.response_message import ErrorMessages


@allure.epic("Авторизация")
class TestUserLogin:

    def setup_method(self, method):
        with allure.step("Создаём уникального пользователя"):
            self.user = get_valid_user()
            response = requests.post(BASE_URL + AuthEndpoints.REGISTER, json=self.user)
            self.access_token = None
            if response.status_code == 200:
                self.access_token = response.json().get("accessToken")


    @allure.title("Успешный логин пользователя")
    def test_login_valid_user(self):
        response = requests.post(BASE_URL + AuthEndpoints.LOGIN, json={
            "email": self.user["email"],
            "password": self.user["password"]
        })

        assert response.status_code == 200
        assert response.json().get("accessToken") is not None

    
    @pytest.mark.parametrize(
        "email, password, case_title", [
            ("wrong_email@example.com", "correct_password", "Неверный email"),
            ("correct_email", "wrong_password", "Неверный пароль"),
            ("wrong_email@example.com", "wrong_password", "Неверный email и пароль")
        ]
    )
    @allure.title("Негативные проверки логина: {case_title}")
    def test_login_with_invalid_credentials(self, email, password, case_title):
        test_email = self.user["email"] if email == "correct_email" else email
        test_password = self.user["password"] if password == "correct_password" else password

        response = requests.post(BASE_URL + AuthEndpoints.LOGIN, json={
            "email": test_email,
            "password": test_password
        })

        assert response.status_code == 401
        assert response.json()["message"] == ErrorMessages.INVALID_CREDENTIALS
    
    def teardown_method(self, method):
        with allure.step("Удаляем пользователя, если он был создан"):
            if self.access_token:
                headers = {"Authorization": self.access_token}
                requests.delete(BASE_URL + AuthEndpoints.DELETE_USER, headers=headers)
                