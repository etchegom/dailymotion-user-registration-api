from __future__ import annotations

import re
from unittest.mock import patch

from app.security import check_password
from app.security import generate_activation_code
from app.security import hash_password


class TestHashPassword:
    def test_returns_a_string(self):
        result = hash_password("mysecretpassword")
        assert isinstance(result, str)

    def test_hash_is_not_plaintext(self):
        password = "mysecretpassword"
        result = hash_password(password)
        assert result != password

    def test_same_password_produces_different_hashes(self):
        password = "mysecretpassword"
        hash1 = hash_password(password)
        hash2 = hash_password(password)
        assert hash1 != hash2

    def test_different_passwords_produce_different_hashes(self):
        hash1 = hash_password("password1")
        hash2 = hash_password("password2")
        assert hash1 != hash2


class TestCheckPassword:
    def test_correct_password_returns_true(self):
        password = "mysecretpassword"
        hashed = hash_password(password)
        assert check_password(password, hashed) is True

    def test_wrong_password_returns_false(self):
        hashed = hash_password("correctpassword")
        assert check_password("wrongpassword", hashed) is False

    def test_empty_password_against_its_hash_returns_true(self):
        hashed = hash_password("")
        assert check_password("", hashed) is True

    def test_empty_password_against_non_empty_hash_returns_false(self):
        hashed = hash_password("notempty")
        assert check_password("", hashed) is False

    def test_case_sensitive(self):
        hashed = hash_password("Password")
        assert check_password("password", hashed) is False

    def test_check_is_consistent_with_hash(self):
        passwords = ["short", "a longer passphrase!", "p@ssw0rd#123"]
        for password in passwords:
            hashed = hash_password(password)
            assert check_password(password, hashed) is True
            assert check_password(password + "x", hashed) is False


class TestGenerateActivationCode:
    def test_returns_a_string(self):
        code = generate_activation_code()
        assert isinstance(code, str)

    def test_code_is_four_digits(self):
        code = generate_activation_code()
        assert re.fullmatch(r"\d{4}", code), f"Expected 4-digit string, got: {code!r}"

    def test_code_is_zero_padded(self):
        with patch("app.security.random.randint", return_value=7):
            code = generate_activation_code()
        assert code == "0007"

    def test_code_for_zero(self):
        with patch("app.security.random.randint", return_value=0):
            code = generate_activation_code()
        assert code == "0000"

    def test_code_for_max_value(self):
        with patch("app.security.random.randint", return_value=9999):
            code = generate_activation_code()
        assert code == "9999"

    def test_randint_called_with_correct_bounds(self):
        with patch("app.security.random.randint", return_value=42) as mock_randint:
            generate_activation_code()
        mock_randint.assert_called_once_with(0, 9999)

    def test_multiple_calls_can_produce_different_codes(self):
        codes = {generate_activation_code() for _ in range(50)}
        assert len(codes) > 1
