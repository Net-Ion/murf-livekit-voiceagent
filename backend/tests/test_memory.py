import os
import sys
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__)), "src"))
from memory_service import init_db, lookup_user, save_user_memory, is_memory_enabled, DB_PATH

TEST_DB_PATH = os.path.join(os.path.dirname(__file__), "test_bharat_memory.db")

@pytest.fixture(autouse=True)
def setup_teardown_db():
    if os.path.exists(TEST_DB_PATH):
        os.remove(TEST_DB_PATH)
    init_db(TEST_DB_PATH)
    yield
    if os.path.exists(TEST_DB_PATH):
        os.remove(TEST_DB_PATH)

def test_db_initialization():
    assert is_memory_enabled(TEST_DB_PATH) is True
    assert os.path.exists(TEST_DB_PATH) is True

def test_save_and_lookup_user():
    user_id = "demo001"
    name = "नीलांचल"
    lang = "hi"
    schemes = "प्रधानमंत्री मुद्रा योजना"
    eligibility = "Eligible for Kishore loan up to Rs 5 Lakhs"

    save_success = save_user_memory(
        user_id=user_id,
        name=name,
        language_preference=lang,
        schemes_checked=schemes,
        eligibility_answers=eligibility,
        db_path=TEST_DB_PATH,
    )
    assert save_success is True

    user = lookup_user(user_id, db_path=TEST_DB_PATH)
    assert user is not None
    assert user["user_id"] == "demo001"
    assert user["name"] == "नीलांचल"
    assert user["language_preference"] == "hi"
    assert "प्रधानमंत्री मुद्रा योजना" in user["schemes_checked"]
    assert user["eligibility_answers"] == eligibility

def test_lookup_nonexistent_user():
    user = lookup_user("unknown_user", db_path=TEST_DB_PATH)
    assert user is None

def test_update_existing_user():
    save_user_memory(
        user_id="demo002",
        name="Ramesh",
        language_preference="en",
        schemes_checked="Atal Pension Yojana",
        eligibility_answers="",
        db_path=TEST_DB_PATH,
    )
    save_user_memory(
        user_id="demo002",
        name="Ramesh Kumar",
        language_preference="en",
        schemes_checked="PM Kisan",
        eligibility_answers="Eligible",
        db_path=TEST_DB_PATH,
    )
    user = lookup_user("demo002", db_path=TEST_DB_PATH)
    assert user["name"] == "Ramesh Kumar"
    assert "Atal Pension Yojana" in user["schemes_checked"]
    assert "PM Kisan" in user["schemes_checked"]
    assert user["eligibility_answers"] == "Eligible"
