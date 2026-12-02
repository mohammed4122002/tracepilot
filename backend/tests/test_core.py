from app.costs import estimate_cost
from app.security import create_api_key, hash_api_key, hash_password, verify_password

def test_password_hash_is_not_plaintext_and_verifies():
    hashed = hash_password("strong-test-password-123")
    assert hashed != "strong-test-password-123"
    assert verify_password("strong-test-password-123", hashed)
    assert not verify_password("wrong-password", hashed)

def test_api_key_hashing():
    raw, digest, prefix = create_api_key()
    assert raw.startswith("tp_")
    assert digest == hash_api_key(raw)
    assert prefix == raw[:11]
    assert raw != digest

def test_cost_estimation():
    assert estimate_cost("gpt-4o-mini", 1_000_000, 0) == 0.15
    assert estimate_cost("unknown-model", 1000, 1000) == 0.0
