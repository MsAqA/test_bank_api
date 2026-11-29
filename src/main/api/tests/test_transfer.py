import pytest
from sqlalchemy.orm import Session

from src.main.api.classes.api_manager import ApiManager
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.generators.test_data_generator import TestDataGenerator
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.create_account_response import CreateAccountResponse
from src.main.api.models.deposit_request import DepositRequest
from src.main.api.models.transfer_request import TransferRequest


@pytest.mark.api
class TestTransfer:

    def test_transfer(
        self,
        api_manager: ApiManager,
        transfer_precondition: tuple[CreateUserRequest, CreateAccountResponse, CreateAccountResponse, int, int],
        db_session: Session
    ):
        user, account_from, account_to, balance, amount = transfer_precondition

        transfer_request = TransferRequest(
            fromAccountId=account_from.id,
            toAccountId=account_to.id,
            amount=amount
        )

        response = api_manager.user_steps.transfer(
            transfer_request,
            user.username,
            user.password
        )

        assert response.fromAccountIdBalance == balance - amount, "Остаток на счёте отправителя в ответе API рассчитан неверно"

        db_session.expire_all()

        account_from_db = Account.get_account_by_id(db_session, account_from.id)
        account_to_db = Account.get_account_by_id(db_session, account_to.id)

        assert account_from_db is not None, "Счёт отправителя не найден в базе данных после перевода"

        assert account_to_db is not None, "Счёт получателя не найден в базе данных после перевода"

        assert account_from_db.balance == balance - amount, "Баланс счёта отправителя в базе данных изменился некорректно"

        assert account_to_db.balance == amount, "Баланс счёта получателя в базе данных не соответствует сумме перевода"

    def test_transfer_invalid(
        self,
        api_manager: ApiManager,
        create_user_request: CreateUserRequest,
        db_session: Session
    ):
        user = create_user_request

        account_from = api_manager.user_steps.create_account(user)
        account_to = api_manager.user_steps.create_account(user)

        balance = TestDataGenerator.deposit_amount()

        deposit_request = DepositRequest(
            accountId=account_from.id,
            amount=balance
        )

        api_manager.user_steps.deposit(
            deposit_request,
            user.username,
            user.password
        )

        amount = TestDataGenerator.invalid_transfer_amount(balance)

        transfer_request = TransferRequest(
            fromAccountId=account_from.id,
            toAccountId=account_to.id,
            amount=amount
        )

        response = api_manager.user_steps.transfer_invalid(
            transfer_request,
            user.username,
            user.password
        )

        expected_error = (
            f"Insufficient funds. Current balance: {balance:.2f}, "
            f"required: {amount:.2f}"
        )

        assert response.json()["error"] == expected_error, (
            "При переводе суммы, превышающей баланс, API вернуло неожиданную ошибку"
        )

        db_session.expire_all()

        account_from_db = Account.get_account_by_id(db_session, account_from.id)
        account_to_db = Account.get_account_by_id(db_session, account_to.id)

        assert account_from_db is not None, "Счёт отправителя не найден в базе данных после неуспешного перевода"

        assert account_to_db is not None, "Счёт получателя не найден в базе данных после неуспешного перевода"

        assert account_from_db.balance == balance, "Баланс отправителя изменился после неуспешного перевода"

        assert account_to_db.balance == 0, "Баланс получателя изменился после неуспешного перевода"
