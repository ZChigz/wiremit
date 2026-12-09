from decimal import Decimal

from app.fees import calculate_fee

def test_fee_for_10():
    assert calculate_fee(10.00) == Decimal("2.00")

def test_fee_for_50():
    assert calculate_fee(50.00) == Decimal("2.00")


def test_fee_for_66_67():
    assert calculate_fee(66.67) == Decimal("2.00")


def test_fee_for_100():
    assert calculate_fee(100.00) == Decimal("3.00")


def test_fee_for_1000():
    assert calculate_fee(1000.00) == Decimal("30.00")