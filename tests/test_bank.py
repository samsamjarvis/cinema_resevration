import pytest
from decimal import Decimal
from bank import Bank

class TestBank:
    def test_bank_initialization(self, bank_instance):
        """Test Bank class initialization"""
        assert bank_instance.account == "123456789"
        assert bank_instance.balance == Decimal("1000.00")
        assert bank_instance.password == "bankpass"

    def test_deposit_success(self, bank_instance):
        """Test successful deposit"""
        result = bank_instance.deposit(Decimal("100.00"), "bankpass")
        assert result is True
        assert bank_instance.balance == Decimal("1100.00")

    def test_deposit_wrong_password(self, bank_instance):
        """Test deposit with wrong password"""
        result = bank_instance.deposit(Decimal("100.00"), "wrongpass")
        assert result is False
        assert bank_instance.balance == Decimal("1000.00")

    def test_deposit_negative_amount(self, bank_instance):
        """Test deposit with negative amount"""
        result = bank_instance.deposit(Decimal("-100.00"), "bankpass")
        assert result is False
        assert bank_instance.balance == Decimal("1000.00")

    def test_withdraw_success(self, bank_instance):
        """Test successful withdrawal"""
        result = bank_instance.withdraw(Decimal("100.00"), "bankpass")
        assert result is True
        assert bank_instance.balance == Decimal("900.00")

    def test_withdraw_wrong_password(self, bank_instance):
        """Test withdrawal with wrong password"""
        result = bank_instance.withdraw(Decimal("100.00"), "wrongpass")
        assert result is False
        assert bank_instance.balance == Decimal("1000.00")

    def test_withdraw_insufficient_balance(self, bank_instance):
        """Test withdrawal with insufficient balance"""
        result = bank_instance.withdraw(Decimal("2000.00"), "bankpass")
        assert result is False
        assert bank_instance.balance == Decimal("1000.00")

    def test_withdraw_negative_amount(self, bank_instance):
        """Test withdrawal with negative amount"""
        result = bank_instance.withdraw(Decimal("-100.00"), "bankpass")
        assert result is False
        assert bank_instance.balance == Decimal("1000.00")

    def test_get_balance_success(self, bank_instance):
        """Test successful balance check"""
        balance = bank_instance.get_balance("bankpass")
        assert balance == Decimal("1000.00")

    def test_get_balance_wrong_password(self, bank_instance):
        """Test balance check with wrong password"""
        balance = bank_instance.get_balance("wrongpass")
        assert balance is None