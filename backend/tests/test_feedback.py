from app.services.feedback_service import generate_feedback


def test_generate_feedback_with_issues():
    feedback = generate_feedback(
        hand_shape=60,
        motion=80,
        timing=65,
        position=85
    )
    errors = [item["error"] for item in feedback]
    assert "Incorrect Hand Shape" in errors
    assert "Timing Issues" in errors
    assert "Incorrect Motion" not in errors


def test_generate_feedback_perfect():
    feedback = generate_feedback(
        hand_shape=95,
        motion=90,
        timing=92,
        position=98
    )
    assert len(feedback) == 1
    assert feedback[0]["error"] == "No Errors"
