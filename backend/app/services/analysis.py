"""考试数据分析逻辑。"""

from __future__ import annotations

from collections import defaultdict
from statistics import fmean
from typing import Iterable, Sequence

from ..models import StudentScore
from ..schemas import ClassSubjectRate, ExamAnalysisResult, GradeSubjectAverage

SUBJECTS = ("语文", "数学", "英语")


def _trimmed_average(scores: Sequence[float]) -> tuple[float | None, int | None]:
    """计算去掉最高1名、最低2名后的人数与平均分。"""

    ordered = sorted(scores, reverse=True)
    if len(ordered) <= 3:
        return None, None
    trimmed = ordered[1:-2]
    if not trimmed:
        return None, None
    return float(fmean(trimmed)), len(trimmed)


def calculate_grade_subject_averages(scores: Iterable[StudentScore]) -> list[GradeSubjectAverage]:
    """计算年级维度的单科平均分。"""

    bucket: dict[tuple[str, str], list[float]] = defaultdict(list)
    for record in scores:
        subject = record.subject.strip() if record.subject else ""
        if subject not in SUBJECTS:
            continue
        bucket[(record.grade.strip(), subject)].append(float(record.score))

    result: list[GradeSubjectAverage] = []
    for (grade, subject), subject_scores in bucket.items():
        trimmed_avg, trimmed_count = _trimmed_average(subject_scores)
        raw_avg = fmean(subject_scores) if subject_scores else None
        result.append(
            GradeSubjectAverage(
                grade=grade,
                subject=subject,
                count=len(subject_scores),
                trimmed_count=trimmed_count,
                trimmed_average=trimmed_avg,
                raw_average=float(raw_avg) if raw_avg is not None else None,
            )
        )

    result.sort(key=lambda item: (item.grade, SUBJECTS.index(item.subject)))
    return result


def calculate_class_subject_rates(scores: Iterable[StudentScore]) -> list[ClassSubjectRate]:
    """计算班级一分四率并完成排名。"""

    grouped: dict[tuple[str, str, str], list[float]] = defaultdict(list)
    for record in scores:
        subject = record.subject.strip() if record.subject else ""
        if subject not in SUBJECTS:
            continue
        grouped[(record.grade.strip(), record.class_name.strip(), subject)].append(float(record.score))

    raw_rates: list[ClassSubjectRate] = []
    for (grade, class_name, subject), values in grouped.items():
        total = len(values)
        if total == 0:
            continue
        high_count = sum(1 for value in values if value >= 95)
        excellent_count = sum(1 for value in values if value >= 86)
        pass_count = sum(1 for value in values if value >= 60)
        low_count = sum(1 for value in values if value <= 40)

        raw_rates.append(
            ClassSubjectRate(
                grade=grade,
                class_name=class_name,
                subject=subject,
                total=total,
                high_count=high_count,
                excellent_count=excellent_count,
                pass_count=pass_count,
                low_count=low_count,
                high_rate=high_count / total,
                excellent_rate=excellent_count / total,
                pass_rate=pass_count / total,
                low_rate=low_count / total,
            )
        )

    # 按照年级+科目进行排名
    grouped_rates: dict[tuple[str, str], list[ClassSubjectRate]] = defaultdict(list)
    for rate in raw_rates:
        grouped_rates[(rate.grade, rate.subject)].append(rate)

    ranked_rates: list[ClassSubjectRate] = []
    for group_key, group_rates in grouped_rates.items():
        # 按高分率、优秀率、及格率降序，低分率升序
        group_rates.sort(
            key=lambda item: (
                -item.high_rate,
                -item.excellent_rate,
                -item.pass_rate,
                item.low_rate,
                item.class_name,
            )
        )

        previous_key: tuple[float, float, float, float] | None = None
        current_rank = 0
        for index, rate in enumerate(group_rates, start=1):
            metrics = (rate.high_rate, rate.excellent_rate, rate.pass_rate, rate.low_rate)
            if metrics != previous_key:
                current_rank = index
                previous_key = metrics
            rate.rank = current_rank
            ranked_rates.append(rate)

    ranked_rates.sort(
        key=lambda item: (
            item.grade,
            SUBJECTS.index(item.subject),
            item.rank or 0,
            item.class_name,
        )
    )
    return ranked_rates


def build_exam_analysis(scores: Iterable[StudentScore]) -> ExamAnalysisResult:
    """根据数据库成绩记录生成完整的分析结果。"""

    scores_list = list(scores)
    return ExamAnalysisResult(
        grade_subject_averages=calculate_grade_subject_averages(scores_list),
        class_subject_rates=calculate_class_subject_rates(scores_list),
    )

