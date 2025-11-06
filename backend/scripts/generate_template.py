"""生成考试成绩Excel模板。"""

from pathlib import Path
from typing import Iterable

from openpyxl import Workbook
from openpyxl.utils import get_column_letter

HEADERS: tuple[str, ...] = ("年级", "班级", "姓名", "语文", "数学", "英语", "总分")
SAMPLE_ROW: tuple[str | int | float, ...] = (
    "三年级",
    "三年级一班",
    "张三",
    96,
    94,
    92,
    282,
)


def _auto_width(row: Iterable[str | int | float], worksheet) -> None:
    for index, value in enumerate(row, start=1):
        content = str(value)
        worksheet.column_dimensions[get_column_letter(index)].width = max(len(content) * 2, 12)


def main() -> None:
    target_dir = Path("backend/app/templates")
    target_dir.mkdir(parents=True, exist_ok=True)
    target_file = target_dir / "exam_template.xlsx"

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "成绩模板"
    sheet.append(list(HEADERS))
    sheet.append(list(SAMPLE_ROW))

    _auto_width(HEADERS, sheet)

    workbook.save(target_file)
    print(f"模板已生成: {target_file}")


if __name__ == "__main__":
    main()

