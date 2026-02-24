from __future__ import annotations

import random

from pwdlib import PasswordHash

# Password hashing strategy
# -------------------------
# We use `pwdlib.PasswordHash.recommended()`, which is configured to use
# Argon2 via the `argon2` extra. `recommended()` provides secure, modern
# defaults for interactive logins (memory-hard, GPU-resistant hashing)
# without requiring manual parameter tuning here.
#
# If you need to adjust hashing cost (e.g., due to performance or security
# requirements), prefer constructing the hasher explicitly instead of
# changing individual call sites:
#
#     from pwdlib import PasswordHash
#     password_hash = PasswordHash.from_parameters(
#         algorithm="argon2id",
#         memory_cost=...,
#         time_cost=...,
#         parallelism=...,
#     )
#
# See the pwdlib and Argon2 documentation for recommended parameter ranges:
# https://pwdlib.readthedocs.io/ and https://argon2-cffi.readthedocs.io/

password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def check_password(password: str, hashed_password: str) -> bool:
    return password_hash.verify(password, hashed_password)


def generate_activation_code() -> str:
    return f"{random.randint(0, 9999):04d}"
