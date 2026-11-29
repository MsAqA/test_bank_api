import pytest
from sqlalchemy.orm import Session

from src.main.api.classes.api_manager import ApiManager
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.generators.test_data_generator import TestDataGenerator
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.create_account_response import CreateAccountResponse
from src.main.api.models.deposit_request import DepositRequest


@pytest.mark.api
class TestDeposit:

    def test_deposit(
        self,
        api_manager: ApiManager,
        created_account: tuple[CreateUserRequest, CreateAccountResponse],
        db_session: Session
    ):
        user, account = created_account

        amount = TestDataGenerator.deposit_amount()

        deposit_request = DepositRequest(
            accountId=account.id,
            amount=amount
        )

        response = api_manager.user_steps.deposit(
            deposit_request,
            user.username,
            user.password
        )

        assert response.balance == amount, "Баланс в ответе API не соответствует сумме пополнения"

        db_session.expire_all()
        account_from_db = Account.get_account_by_id(db_session, account.id)

        assert account_from_db is not None, "Созданный счёт не найден в базе данных"

        assert account_from_db.balance == amount, "Баланс счёта в базе данных не соответствует сумме пополнения"

        assert account_from_db.balance == response.balance, "Баланс счёта в базе данных отличается от баланса в ответе API"

    def test_deposit_invalid(
        self,
        api_manager: ApiManager,
        created_account: tuple[CreateUserRequest, CreateAccountResponse],
        db_session: Session
    ):
        user, account = created_account

        deposit_request = DepositRequest(
            accountId=account.id,
            amount=TestDataGenerator.invalid_deposit_amount()
        )

        response = api_manager.user_steps.deposit_invalid(
            deposit_request,
            user.username,
            user.password
        )

        assert response.json()["error"] == "Amount must be between 1000 and 9000", "При некорректной сумме пополнения API вернуло неожиданную ошибку"

        db_session.expire_all()
        account_from_db = Account.get_account_by_id(db_session, account.id)

        assert account_from_db is not None, "Счёт не найден в базе данных после неуспешного пополнения"

        assert account_from_db.balance == 0, "Баланс счёта изменился после попытки пополнения на некорректную сумму"




