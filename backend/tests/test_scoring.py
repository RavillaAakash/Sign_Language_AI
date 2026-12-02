from app.services.scoring_service import calculate_learning_score, calculate_mastery


def test_calculate_learning_score():
    # Formula: 0.40 * 90 + 0.25 * 80 + 0.15 * 100 + 0.10 * 70 + 0.10 * 80
    # = 36 + 20 + 15 + 7 + 8 = 86.0
    score = calculate_learning_score(
        gesture_accuracy=90,
        assessment_score=80,
        lesson_completion=100,
        practice_consistency=70,
        improvement_rate=80
    )
    assert score == 86.0


def test_calculate_mastery_levels():
    assert calculate_mastery(95) == "Professional"
    assert calculate_mastery(80) == "Advanced"
    assert calculate_mastery(60) == "Intermediate"
    assert calculate_mastery(40) == "Beginner"
