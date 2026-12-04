from nova.intent import detect_intent


def test_system_intent():
    assert detect_intent("Please analyze my laptop").name == "system_status"


def test_application_intent():
    intent = detect_intent("Launch Notepad")
    assert intent.name == "open_application"
    assert intent.entities["application"] == "notepad"


def test_unknown_intent_is_chat():
    assert detect_intent("Tell me a story").name == "chat"
