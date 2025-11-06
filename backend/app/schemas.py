"""Pydantic数据模型。"""

from __future__ import annotations

from datetime import date

from pydantic import BaseModel, Field


class StudentScoreBase(BaseModel):
    """学生成绩的基础字段。"""

    grade: str = Field(..., description="年级，例如三年级")
    class_name: str = Field(..., description="班级，例如三年级一班")
    student_name: str = Field(..., description="学生姓名")
    subject: str = Field(..., description="科目：语文/数学/英语")
    score: float = Field(..., ge=0, le=100, description="单科成绩")


class StudentScoreCreate(StudentScoreBase):
    """创建成绩时使用的模型。"""


class StudentScoreRead(StudentScoreBase):
    """查询成绩时返回的模型。"""

    id: int

    model_config = {"from_attributes": True}


class ExamBase(BaseModel):
    """考试基础字段。"""

    name: str = Field(..., description="考试名称")
    description: str | None = Field(None, description="考试说明")
    exam_date: date | None = Field(None, description="考试日期")


class ExamCreate(ExamBase):
    """创建考试时使用的模型。"""

    scores: list[StudentScoreCreate] = Field(default_factory=list)


class ExamRead(ExamBase):
    """查询考试时返回的模型。"""

    id: int

    model_config = {"from_attributes": True}


class GradeSubjectAverage(BaseModel):
    """年级科目平均分统计。"""

    grade: str
    subject: str
    count: int
    trimmed_count: int | None
    trimmed_average: float | None
    raw_average: float | None


class ClassSubjectRate(BaseModel):
    """班级科目一分四率。"""

    grade: str
    class_name: str
    subject: str
    total: int
    high_count: int
    excellent_count: int
    pass_count: int
    low_count: int
    high_rate: float
    excellent_rate: float
    pass_rate: float
    low_rate: float
    rank: int | None = None


class ExamAnalysisResult(BaseModel):
    """考试统计整体输出。"""

    grade_subject_averages: list[GradeSubjectAverage]
    class_subject_rates: list[ClassSubjectRate]


class ExamAnalysisResponse(BaseModel):
    """带考试信息的统计响应。"""

    exam: ExamRead
    result: ExamAnalysisResult

