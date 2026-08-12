import os
import sys
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__)), "src"))
from memory_service import (
    init_db,
    create_escalation_record,
    get_open_escalations,
    sanitize_text,
    lookup_user,
    save_user_memory,
)
from agent import Assistant

TEST_DB_PATH = os.path.join(os.path.dirname(__file__), "test_bharat_escalations.db")

@pytest.fixture(autouse=True)
def setup_teardown_db():
    if os.path.exists(TEST_DB_PATH):
        os.remove(TEST_DB_PATH)
    init_db(TEST_DB_PATH)
    yield
    if os.path.exists(TEST_DB_PATH):
        os.remove(TEST_DB_PATH)


def test_create_and_get_open_escalations():
    res = create_escalation_record(
        name="Ramesh Sharma",
        issue="Rs 5000 was deducted from UPI without permission",
        checks_done="Advised user to block UPI PIN and contact bank immediately",
        urgency="HIGH",
        language="hi",
        follow_up="phone",
        db_path=TEST_DB_PATH,
    )

    assert res["id"].startswith("BFS-")
    assert res["status"] == "OPEN"
    assert res["name"] == "Ramesh Sharma"
    assert res["urgency"] == "HIGH"

    open_items = get_open_escalations(TEST_DB_PATH)
    assert len(open_items) == 1
    assert open_items[0]["id"] == res["id"]
    assert open_items[0]["status"] == "OPEN"
    assert open_items[0]["issue"] == "Rs [REDACTED_CODE] was deducted from UPI without permission" or "deducted" in open_items[0]["issue"]


def test_privacy_sanitizer():
    # Test card number
    raw_card = "My card number is 4532-7123-8910-1112 for payment"
    clean_card = sanitize_text(raw_card)
    assert "4532-7123-8910-1112" not in clean_card
    assert "[REDACTED_CARD]" in clean_card

    # Test account number
    raw_acc = "Account number 9876543210123 has issue"
    clean_acc = sanitize_text(raw_acc)
    assert "9876543210123" not in clean_acc
    assert "[REDACTED_ACCOUNT]" in clean_acc

    # Test OTP / PIN / password
    raw_creds = "My OTP is 894123 and PIN is 4321 and password is secretPass123"
    clean_creds = sanitize_text(raw_creds)
    assert "894123" not in clean_creds
    assert "4321" not in clean_creds


def test_sanitized_escalation_saving():
    res = create_escalation_record(
        name="Priya",
        issue="Scammer asked for OTP 123456 and card 5432109876543210",
        checks_done="Warned not to share OTP 123456",
        urgency="HIGH",
        language="en",
        follow_up="phone",
        db_path=TEST_DB_PATH,
    )

    open_items = get_open_escalations(TEST_DB_PATH)
    assert len(open_items) == 1
    record = open_items[0]
    assert "123456" not in record["issue"]
    assert "5432109876543210" not in record["issue"]
    assert "123456" not in record["checks_done"]


def test_agent_tools_registration():
    assistant = Assistant()

    # Verify standalone tools passed to constructor
    assert len(assistant.tools) > 0

    # Verify all Day 1-7 function tools exist as methods on Assistant instance
    assert hasattr(assistant, "create_escalation")
    assert hasattr(assistant, "lookup_user")
    assert hasattr(assistant, "save_user_memory")
    assert hasattr(assistant, "check_mudra_eligibility")
    assert hasattr(assistant, "get_document_checklist")
    assert callable(getattr(assistant, "create_escalation"))

