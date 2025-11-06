"""考试相关API路由。"""

from __future__ import annotations

from datetime import date
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from ..database import get_db
from ..models import Exam, StudentScore
from ..schemas import ExamAnalysisResponse, ExamAnalysisResult, ExamRead
from ..services.analysis import build_exam_analysis
from ..services.importer import DataImportError, parse_exam_workbook


router = APIRouter(prefix="/exams", tags=["考试数据"])

TEMPLATE_PATH = Path(__file__).parent.parent / "templates" / "exam_template.xlsx"


def _upsert_exam(
    session: Session,
    *,
    exam_name: str,
    exam_date: date | None,
    description: str | None,
) -> Exam:
    statement = select(Exam).where(Exam.name == exam_name)
    if exam_date:
        statement = statement.where(Exam.exam_date == exam_date)
    exam = session.execute(statement).scalar_one_or_none()

    if exam:
        exam.description = description
        if exam_date:
            exam.exam_date = exam_date
        # 清空旧成绩
        exam.scores.clear()
        session.flush()
        return exam

    exam = Exam(name=exam_name, description=description, exam_date=exam_date)
    session.add(exam)
    session.flush()
    return exam


@router.post("/upload", response_model=ExamAnalysisResponse)
async def upload_exam_scores(
    *,
    session: Session = Depends(get_db),
    exam_name: str = Form(..., description="考试名称"),
    exam_date: date | None = Form(None, description="考试日期"),
    description: str | None = Form(None, description="考试说明"),
    file: UploadFile = File(..., description="Excel 成绩文件"),
) -> ExamAnalysisResponse:
    """上传Excel文件并立即返回分析数据。"""

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="上传文件为空")

    try:
        parsed_scores = parse_exam_workbook(content)
    except DataImportError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    exam = _upsert_exam(
        session,
        exam_name=exam_name,
        exam_date=exam_date,
        description=description,
    )

    for score in parsed_scores:
        exam.scores.append(
            StudentScore(
                grade=score.grade,
                class_name=score.class_name,
                student_name=score.student_name,
                subject=score.subject,
                score=score.score,
            )
        )

    session.flush()
    analysis_result: ExamAnalysisResult = build_exam_analysis(exam.scores)
    session.commit()

    exam_read = ExamRead.model_validate(exam)
    return ExamAnalysisResponse(exam=exam_read, result=analysis_result)


@router.get("/{exam_id}/analysis", response_model=ExamAnalysisResponse)
def get_exam_analysis(exam_id: int, session: Session = Depends(get_db)) -> ExamAnalysisResponse:
    """查询指定考试的统计数据。"""

    statement = (
        select(Exam)
        .options(selectinload(Exam.scores))
        .where(Exam.id == exam_id)
    )
    exam = session.execute(statement).scalar_one_or_none()
    if not exam:
        raise HTTPException(status_code=404, detail="未找到对应考试")

    analysis = build_exam_analysis(exam.scores)
    return ExamAnalysisResponse(exam=ExamRead.model_validate(exam), result=analysis)


@router.get("/", response_model=list[ExamRead])
def list_exams(session: Session = Depends(get_db)) -> list[ExamRead]:
    """列出所有已导入考试。"""

    exams = session.execute(select(Exam)).scalars().all()
    return [ExamRead.model_validate(item) for item in exams]


@router.get("/template")
def download_template() -> FileResponse:
    """下载Excel导入模板。"""

    if not TEMPLATE_PATH.exists():
        raise HTTPException(status_code=404, detail="模板文件尚未准备好")
    return FileResponse(
        TEMPLATE_PATH,
        filename="exam_template.xlsx",
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

