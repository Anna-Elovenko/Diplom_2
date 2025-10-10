import requests
import allure
import pytest

from data.user_data import get_valid_user
from data.endpoints import BASE_URL, AuthEndpoints
from data.response_message import ErrorMessages


@allure.epic("Регистрация пользователя")
class TestUserRegistration:
    
    def setup_method(self, method):
        self.access_token = None


    @allure.title("Создание уникального пользователя")
    def test_create_unique_user(self):
        user = get_valid_user()
        response = requests.post(BASE_URL + AuthEndpoints.REGISTER, json=user)

        assert response.status_code == 200
        assert response.json().get("success") is True
        
        self.access_token = response.json().get("accessToken")

    @allure.title("Создание уже зарегистрированного пользователя")
    def test_create_existing_user(self):
        user = get_valid_user()

        # Создаём пользователя
        response_1 = requests.post(BASE_URL + AuthEndpoints.REGISTER, json=user)
        assert response_1.status_code == 200

        # Пробуем создать того же ещё раз
        response_2 = requests.post(BASE_URL + AuthEndpoints.REGISTER, json=user)
        assert response_2.status_code == 403
        assert response_2.json().get("message") == ErrorMessages.USER_ALREADY_EXISTS

    @allure.title("Создание пользователя без обязательного поля")
    @pytest.mark.parametrize("missing_field", ["email", "password", "name"])
    def test_create_user_missing_required_fields(self, missing_field):
        user = get_valid_user()
        user.pop(missing_field)

        response = requests.post(BASE_URL + AuthEndpoints.REGISTER, json=user)

        assert response.status_code == 403
        assert response.json().get("message") == ErrorMessages.REQUIRED_FIELDS_MISSING
        
    
    def teardown_method(self, method):
        with allure.step("Удаляем пользователя, если он был создан"):
            if self.access_token:
                headers = {"Authorization": self.access_token}
                requests.delete(BASE_URL + AuthEndpoints.DELETE_USER, headers=headers)
