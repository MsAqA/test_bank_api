import pytest
from sqlalchemy.orm import Session

from src.main.api.classes.api_manager import ApiManager
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.generators.test_data_generator import TestDataGenerator
from src.main.api.models.create_credit_user_request import CreateCreditUserRequest
from src.main.api.models.create_account_response import CreateAccountResponse
from src.main.api.models.get_credit_request import GetCreditRequest


@pytest.mark.api
class TestGetCredit:

    def test_get_credit(
        self,
        api_manager: ApiManager,
        credit_precondition: tuple[CreateCreditUserRequest, CreateAccountResponse],
        db_session: Session
    ):
        user, account = credit_precondition

        amount = TestDataGenerator.credit_amount()

        get_credit_request = GetCreditRequest(
            accountId=account.id,
            amount=amount,
            termMonths=TestDataGenerator.credit_term_months()
        )

        response = api_manager.user_steps.get_credit(
            get_credit_request,
            user.username,
            user.password
        )

        assert response.balance == amount, "Баланс в ответе API не соответствует сумме оформленного кредита"

        db_session.expire_all()
        account_from_db = Account.get_account_by_id(db_session, account.id)

        assert account_from_db is not None, "Счёт не найден в базе данных после оформления кредита"

        assert account_from_db.balance == amount, "Баланс счёта в базе данных не увеличился на сумму кредита"

        assert account_from_db.balance == response.balance, "Баланс счёта в базе данных отличается от баланса в ответе API"

    def test_get_credit_invalid(
        self,
        api_manager: ApiManager,
        credit_precondition: tuple[CreateCreditUserRequest, CreateAccountResponse],
        db_session: Session
    ):
        user, account = credit_precondition

        amount = TestDataGenerator.invalid_credit_amount()

        get_credit_request = GetCreditRequest(
            accountId=account.id,
            amount=amount,
            termMonths=TestDataGenerator.credit_term_months()
        )

        response = api_manager.user_steps.get_credit_invalid(
            get_credit_request,
            user.username,
            user.password
        )

        assert response.json()["error"] == "Amount must be between 5000 and 15000", "При оформлении кредита на недопустимую сумму API вернуло неожиданную ошибку"

        db_session.expire_all()
        account_from_db = Account.get_account_by_id(db_session, account.id)

        assert account_from_db is not None, "Счёт не найден в базе данных после неуспешного оформления кредита"

        assert account_from_db.balance == 0, "Баланс счёта изменился после попытки оформить кредит на недопустимую сумму"
