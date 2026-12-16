"""Tests written from implementation only, without seeing the docstring."""

from validators import is_valid_email, password_strength


def test_email_without_at_sign_is_rejected_by_implementation():
    assert is_valid_email("user.example.com") is False


def test_email_with_at_sign_is_accepted_by_implementation():
    assert is_valid_email("user@example.com") is True


def test_email_ending_with_test_com_is_rejected_by_implementation():
    assert is_valid_email("user@test.com") is False


def test_password_classification_matches_implementation_branches():
    assert password_strength("short1") == "weak"
    assert password_strength("abcdefgh") == "medium"
    assert password_strength("abc12345") == "strong"

