"""Excel 成绩导入相关逻辑。"""

from __future__ import annotations

from io import BytesIO

from openpyxl import load_workbook

from ..schemas import StudentScoreCreate
from .analysis import SUBJECTS


class DataImportError(ValueError):
    """Excel数据不符合预期时抛出的异常。"""


REQUIRED_COLUMNS = ("年级", "班级", "姓名", "语文", "数学", "英语", "总分")
SUBJECT_COLUMNS = ("语文", "数学", "英语")


def _ensure_header(headers: dict[str, int]) -> None:
    missing = [column for column in REQUIRED_COLUMNS if column not in headers]
    if missing:
        raise DataImportError(f"Excel 缺少必要列：{', '.join(missing)}")


def parse_exam_workbook(content: bytes) -> list[StudentScoreCreate]:
    """解析Excel文件并转换成学生成绩列表。"""

    try:
        workbook = load_workbook(BytesIO(content), data_only=True)
    except Exception as exc:  # pragma: no cover - openpyxl 已覆盖大部分异常
        raise DataImportError("Excel 文件无法读取，请确认格式是否正确。") from exc

    sheet = workbook.active
    headers: dict[str, int] = {}
    for column, cell in enumerate(sheet[1], start=1):
        if cell.value is None:
            continue
        headers[str(cell.value).strip()] = column

    _ensure_header(headers)

    results: list[StudentScoreCreate] = []
    for row in sheet.iter_rows(min_row=2):
        row_index = row[0].row
        row_data = {column: row[headers[column] - 1].value for column in REQUIRED_COLUMNS}
        if all(value in (None, "") for value in row_data.values()):
            continue

        grade_raw = row_data["年级"]
        class_raw = row_data["班级"]
        name_raw = row_data["姓名"]
        if grade_raw in (None, ""):
            raise DataImportError(f"第 {row_index} 行缺少年级信息")
        if class_raw in (None, ""):
            raise DataImportError(f"第 {row_index} 行缺少班级信息")
        if name_raw in (None, ""):
            raise DataImportError(f"第 {row_index} 行缺少姓名信息")

        grade = str(grade_raw).strip()
        class_name = str(class_raw).strip()
        student_name = str(name_raw).strip()

        subject_scores: list[StudentScoreCreate] = []
        for subject in SUBJECT_COLUMNS:
            raw_score = row_data.get(subject)
            if raw_score in (None, ""):
                continue
            try:
                score_value = float(raw_score)
            except (TypeError, ValueError) as exc:
                raise DataImportError(f"第 {row_index} 行的 {subject} 成绩无法转换为数字：{raw_score}") from exc

            subject_scores.append(
                StudentScoreCreate(
                    grade=grade,
                    class_name=class_name,
                    student_name=student_name,
                    subject=subject,
                    score=score_value,
                )
            )

        if not subject_scores:
            raise DataImportError(f"第 {row_index} 行未提供任何科目成绩")

        total_raw = row_data.get("总分")
        if total_raw not in (None, ""):
            try:
                float(total_raw)
            except (TypeError, ValueError) as exc:
                raise DataImportError(f"第 {row_index} 行的总分无法转换为数字：{total_raw}") from exc

        results.extend(subject_scores)

    if not results:
        raise DataImportError("Excel 中未读取到任何成绩数据。")

    return results

