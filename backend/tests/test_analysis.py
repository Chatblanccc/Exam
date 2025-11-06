"""analysis 服务层单元测试。"""

from backend.app.models import StudentScore
from backend.app.services.analysis import (
    build_exam_analysis,
    calculate_class_subject_rates,
    calculate_grade_subject_averages,
)


def _score(grade: str, clazz: str, name: str, subject: str, score: float) -> StudentScore:
    return StudentScore(
        exam_id=1,
        grade=grade,
        class_name=clazz,
        student_name=name,
        subject=subject,
        score=score,
    )


def test_calculate_grade_subject_averages_trimmed_mean():
    scores = [
        _score("三年级", "一班", "A", "语文", 100),
        _score("三年级", "一班", "B", "语文", 98),
        _score("三年级", "二班", "C", "语文", 90),
        _score("三年级", "二班", "D", "语文", 80),
        _score("三年级", "三班", "E", "语文", 60),
    ]

    result = calculate_grade_subject_averages(scores)
    chinese_stats = next(item for item in result if item.subject == "语文")

    assert chinese_stats.count == 5
    assert chinese_stats.trimmed_count == 2
    assert round(chinese_stats.trimmed_average, 2) == 94.0
    assert round(chinese_stats.raw_average, 2) == 85.6


def test_calculate_grade_subject_averages_not_enough_samples():
    scores = [
        _score("四年级", "一班", "F", "数学", 90),
        _score("四年级", "一班", "G", "数学", 80),
        _score("四年级", "二班", "H", "数学", 70),
    ]

    result = calculate_grade_subject_averages(scores)
    math_stats = next(item for item in result if item.subject == "数学")

    assert math_stats.trimmed_average is None
    assert math_stats.trimmed_count is None
    assert round(math_stats.raw_average, 2) == 80.0


def test_calculate_class_subject_rates_and_ranking():
    scores = [
        _score("三年级", "一班", "A", "英语", 96),
        _score("三年级", "一班", "B", "英语", 88),
        _score("三年级", "一班", "C", "英语", 76),
        _score("三年级", "二班", "D", "英语", 90),
        _score("三年级", "二班", "E", "英语", 60),
        _score("三年级", "二班", "F", "英语", 42),
        _score("三年级", "三班", "G", "英语", 95),
        _score("三年级", "三班", "H", "英语", 96),
        _score("三年级", "三班", "I", "英语", 30),
    ]

    rates = [item for item in calculate_class_subject_rates(scores) if item.subject == "英语"]

    assert len(rates) == 3
    first = next(item for item in rates if item.class_name == "一班")
    assert round(first.high_rate, 2) == 0.33
    assert round(first.excellent_rate, 2) == 0.67
    assert round(first.pass_rate, 2) == 1.0
    assert first.rank == 2  # 三班拥有更高的高分率

    top = next(item for item in rates if item.class_name == "三班")
    assert top.rank == 1
    assert round(top.high_rate, 2) == 0.67


def test_build_exam_analysis_combines_results():
    scores = [
        _score("三年级", "一班", "A", "语文", 96),
        _score("三年级", "一班", "B", "语文", 88),
        _score("三年级", "二班", "C", "语文", 75),
        _score("三年级", "一班", "D", "数学", 80),
        _score("三年级", "二班", "E", "数学", 70),
        _score("三年级", "二班", "F", "数学", 60),
        _score("三年级", "一班", "G", "英语", 90),
        _score("三年级", "二班", "H", "英语", 92),
        _score("三年级", "三班", "I", "英语", 55),
    ]

    result = build_exam_analysis(scores)

    assert result.grade_subject_averages
    assert result.class_subject_rates

