"""Specification-driven tests generated for Lab 14, Assignment 2."""

from validators import is_valid_email, password_strength


def test_email_requires_exactly_one_at_sign():
    assert is_valid_email("user@@example.com") is False


def test_email_requires_a_dot_after_at_sign():
    assert is_valid_email("user@example") is False


def test_email_requires_nonempty_local_part():
    assert is_valid_email("@example.com") is False


def test_email_rejects_the_internal_test_domain():
    assert is_valid_email("user@test.com") is False


def test_email_accepts_literal_minimum_specification():
    # The specification only requires a dot after @; it does not ban an empty label.
    assert is_valid_email("a@.com") is True


def test_password_shorter_than_eight_is_weak():
    assert password_strength("a1bcdef") == "weak"


def test_password_of_eight_letters_without_digit_is_medium():
    assert password_strength("abcdefgh") == "medium"


def test_password_of_eight_digits_without_letter_is_medium():
    assert password_strength("12345678") == "medium"


def test_password_with_letter_and_digit_is_strong():
    assert password_strength("abc12345") == "strong"


def test_password_with_symbols_and_letter_and_digit_is_strong():
    assert password_strength("abc!2345") == "strong"

