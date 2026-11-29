import pytest

from src.main.api.models.deposit_request import DepositRequest
from src.main.api.models.get_credit_request import GetCreditRequest
from src.main.api.generators.test_data_generator import TestDataGenerator


@pytest.fixture
def created_account(api_manager, create_user_request):
    account_response = api_manager.user_steps.create_account(create_user_request)
    return create_user_request, account_response


@pytest.fixture
def created_credit_account(api_manager, create_credit_user_request):
    account_response = api_manager.user_steps.create_account(create_credit_user_request)
    return create_credit_user_request, account_response


@pytest.fixture
def transfer_precondition(api_manager, create_user_request):
    account_from = api_manager.user_steps.create_account(create_user_request)
    account_to = api_manager.user_steps.create_account(create_user_request)

    balance = TestDataGenerator.deposit_amount()
    transfer_amount = TestDataGenerator.transfer_amount(balance)

    deposit_request = DepositRequest(
        accountId=account_from.id,
        amount=balance
    )

    api_manager.user_steps.deposit(
        deposit_request,
        create_user_request.username,
        create_user_request.password
    )

    return create_user_request, account_from, account_to, balance, transfer_amount


@pytest.fixture
def credit_precondition(created_credit_account):
    return created_credit_account


@pytest.fixture
def repay_credit_precondition(api_manager, created_credit_account):
    user, account = created_credit_account

    credit_amount = TestDataGenerator.credit_amount()

    credit_request = GetCreditRequest(
        accountId=account.id,
        amount=credit_amount,
        termMonths=12
    )

    credit_response = api_manager.user_steps.get_credit(
        credit_request,
        user.username,
        user.password
    )

    return user, account, credit_response, credit_amount
