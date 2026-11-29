import pytest
from sqlalchemy.orm import Session

from src.main.api.classes.api_manager import ApiManager
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.generators.test_data_generator import TestDataGenerator
from src.main.api.models.create_credit_user_request import CreateCreditUserRequest
from src.main.api.models.create_account_response import CreateAccountResponse
from src.main.api.models.get_credit_response import GetCreditResponse
from src.main.api.models.repay_credit_request import RepayCreditRequest


@pytest.mark.api
class TestRepayCredit:

    def test_repay_credit(
        self,
        api_manager: ApiManager,
        repay_credit_precondition: tuple[CreateCreditUserRequest, CreateAccountResponse, GetCreditResponse, int],
        db_session: Session
    ):
        user, account, credit_response, credit_amount = repay_credit_precondition

        repay_credit_request = RepayCreditRequest(
            creditId=credit_response.creditId,
            accountId=account.id,
            amount=credit_amount
        )

        response = api_manager.user_steps.repay_credit(
            repay_credit_request,
            user.username,
            user.password
        )

        assert response.creditId == credit_response.creditId, "В ответе API указан неверный идентификатор погашенного кредита"

        assert response.amountDeposited == credit_amount, "Сумма погашения в ответе API не соответствует сумме платежа"

        db_session.expire_all()
        account_from_db = Account.get_account_by_id(db_session, account.id)

        assert account_from_db is not None, "Счёт не найден в базе данных после погашения кредита"

        assert account_from_db.balance == 0, "Баланс счёта не обнулился после полного погашения кредита"

    def test_repay_credit_invalid(
        self,
        api_manager: ApiManager,
        repay_credit_precondition: tuple[CreateCreditUserRequest, CreateAccountResponse, GetCreditResponse, int],
        db_session: Session
    ):
        user, account, credit_response, credit_amount = repay_credit_precondition

        repay_credit_request = RepayCreditRequest(
            creditId=credit_response.creditId,
            accountId=account.id,
            amount=TestDataGenerator.invalid_repayment_amount(credit_amount)
        )

        response = api_manager.user_steps.repay_credit_invalid(
            repay_credit_request,
            user.username,
            user.password
        )

        expected_error = (
            f"The amount is not enough. Credit balance: -{credit_amount}"
        )

        assert response.json()["error"] == expected_error, (
            "При неполном погашении кредита API вернуло неожиданную ошибку"
        )

        db_session.expire_all()
        account_from_db = Account.get_account_by_id(db_session, account.id)

        assert account_from_db is not None, "Счёт не найден в базе данных после неуспешного погашения кредита"

        assert account_from_db.balance == credit_amount, "Баланс счёта изменился после попытки неполного погашения кредита"



