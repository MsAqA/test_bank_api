import random


class TestDataGenerator:

    @staticmethod
    def deposit_amount() -> int:
        return random.randint(1000, 9000)

    @staticmethod
    def invalid_deposit_amount() -> int:
        return random.randint(1, 999)

    @staticmethod
    def credit_amount() -> int:
        return random.randint(5000, 15000)

    @staticmethod
    def invalid_credit_amount() -> int:
        return random.randint(15001, 20000)

    @staticmethod
    def transfer_amount(balance: int) -> int:
        return random.randint(1, balance - 1)

    @staticmethod
    def invalid_transfer_amount(balance: int) -> int:
        return balance + random.randint(1, 1000)

    @staticmethod
    def invalid_repayment_amount(credit_amount: int) -> int:
        return random.randint(1, credit_amount - 1)

    @staticmethod
    def credit_term_months() -> int:
        return 12

