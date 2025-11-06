"""importer 服务层单元测试。"""

from io import BytesIO

import pytest
from openpyxl import Workbook

from backend.app.services.importer import DataImportError, parse_exam_workbook


def _build_workbook(rows: list[list[object]]) -> bytes:
    workbook = Workbook()
    sheet = workbook.active
    sheet.append(["年级", "班级", "姓名", "语文", "数学", "英语", "总分"])
    for row in rows:
        sheet.append(row)
    buffer = BytesIO()
    workbook.save(buffer)
    return buffer.getvalue()


def test_parse_exam_workbook_returns_scores():
    content = _build_workbook(
        [["三年级", "三年级一班", "张三", 95, 96, 94, 285]]
    )

    scores = parse_exam_workbook(content)

    assert len(scores) == 3
    subjects = {score.subject: score.score for score in scores}
    assert subjects == {"语文": 95.0, "数学": 96.0, "英语": 94.0}


def test_parse_exam_missing_subject_scores_raises():
    content = _build_workbook(
        [["三年级", "三年级一班", "张三", None, None, None, None]]
    )

    with pytest.raises(DataImportError):
        parse_exam_workbook(content)


def test_parse_exam_non_numeric_score_raises():
    content = _build_workbook(
        [["三年级", "三年级一班", "张三", "优秀", 96, 94, 285]]
    )

    with pytest.raises(DataImportError) as exc:
        parse_exam_workbook(content)

    assert "语文" in str(exc.value)

