import { useEffect, useMemo, useState } from "react";
import { Card, Col, Empty, Row, Select, Space, Spin, Table, Typography } from "antd";
import type { ColumnsType } from "antd/es/table";
import { UploadPanel } from "@/components/UploadPanel";
import { RateBadge } from "@/components/RateBadge";
import { useExamAnalysis, useExamList } from "@/hooks/useExamData";
import type { ClassSubjectRate, ExamAnalysisResponse, GradeSubjectAverage } from "@/api/grade";

const { Title, Paragraph } = Typography;

export function DashboardPage() {
  const { data: exams, isLoading: examsLoading } = useExamList();
  const [selectedExam, setSelectedExam] = useState<number | null>(null);

  const {
    data: analysis,
    isFetching: analysisLoading
  } = useExamAnalysis(selectedExam);

  useEffect(() => {
    if (!exams || exams.length === 0) {
      return;
    }
    if (!selectedExam) {
      setSelectedExam(exams[0].id);
    } else if (!exams.some(exam => exam.id === selectedExam)) {
      setSelectedExam(exams[0].id);
    }
  }, [exams, selectedExam]);

  const gradeColumns: ColumnsType<GradeSubjectAverage> = useMemo(
    () => [
      {
        title: "年级",
        dataIndex: "grade",
        key: "grade"
      },
      {
        title: "科目",
        dataIndex: "subject",
        key: "subject"
      },
      {
        title: "人数",
        dataIndex: "count",
        key: "count",
        width: 100
      },
      {
        title: "去极平均分",
        dataIndex: "trimmed_average",
        key: "trimmed_average",
        render: (value: number | null, record) =>
          value != null && record.trimmed_count ? `${value.toFixed(1)} (样本${record.trimmed_count})` : "--"
      },
      {
        title: "原始平均分",
        dataIndex: "raw_average",
        key: "raw_average",
        render: (value: number | null) => (value != null ? value.toFixed(1) : "--")
      }
    ],
    []
  );

  const classColumns: ColumnsType<ClassSubjectRate> = useMemo(
    () => [
      {
        title: "排名",
        dataIndex: "rank",
        key: "rank",
        width: 80,
        render: (value: number | null) => value ?? "--"
      },
      {
        title: "年级",
        dataIndex: "grade",
        key: "grade",
        width: 120
      },
      {
        title: "班级",
        dataIndex: "class_name",
        key: "class_name",
        width: 120
      },
      {
        title: "科目",
        dataIndex: "subject",
        key: "subject",
        width: 100
      },
      {
        title: "人数",
        dataIndex: "total",
        key: "total",
        width: 100
      },
      {
        title: "高分率",
        dataIndex: "high_rate",
        key: "high_rate",
        render: (value: number) => <RateBadge label="高分率" value={value} variant="high" />
      },
      {
        title: "优秀率",
        dataIndex: "excellent_rate",
        key: "excellent_rate",
        render: (value: number) => <RateBadge label="优秀率" value={value} variant="excellent" />
      },
      {
        title: "及格率",
        dataIndex: "pass_rate",
        key: "pass_rate",
        render: (value: number) => <RateBadge label="及格率" value={value} variant="pass" />
      },
      {
        title: "低分率",
        dataIndex: "low_rate",
        key: "low_rate",
        render: (value: number) => <RateBadge label="低分率" value={value} variant="low" />
      }
    ],
    []
  );

  const handleUploaded = (response: ExamAnalysisResponse) => {
    setSelectedExam(response.exam.id);
  };

  return (
    <div className="min-h-screen bg-background">
      <div className="mx-auto max-w-7xl px-6 py-10">
        <Space direction="vertical" size="large" className="w-full">
          <header className="flex flex-col gap-2">
            <Title level={2}>小学考试数据分析</Title>
            <Paragraph type="secondary" className="max-w-2xl">
              支持语文、数学、英语三科成绩分析。系统提供去极平均、原始平均对比，以及班级一分四率排名，帮助快速定位教学优势与薄弱环节。
            </Paragraph>
          </header>

          <UploadPanel onUploaded={handleUploaded} />

          <Card title="已导入考试" loading={examsLoading}>
            {exams && exams.length > 0 ? (
              <Select
                className="w-full md:w-80"
                value={selectedExam ?? undefined}
                onChange={value => setSelectedExam(value)}
                options={exams.map(exam => ({
                  label: `${exam.name}${exam.exam_date ? `（${exam.exam_date}）` : ""}`,
                  value: exam.id
                }))}
              />
            ) : (
              <Empty description="暂无考试数据，请先上传Excel" />
            )}
          </Card>

          <Row gutter={[16, 16]}>
            <Col span={24}>
              <Card
                title="年级科目平均分"
                extra={<span className="text-sm text-muted-foreground">去极平均：去除第一名与最后两名后的平均分</span>}
              >
                <Spin spinning={analysisLoading}>
                  {analysis ? (
                    <Table
                      rowKey={record => `${record.grade}-${record.subject}`}
                      dataSource={analysis.result.grade_subject_averages}
                      columns={gradeColumns}
                      pagination={false}
                    />
                  ) : (
                    <Empty description="暂无数据" />
                  )}
                </Spin>
              </Card>
            </Col>

            <Col span={24}>
              <Card title="班级一分四率排名">
                <Spin spinning={analysisLoading}>
                  {analysis ? (
                    <Table
                      rowKey={record => `${record.grade}-${record.subject}-${record.class_name}`}
                      dataSource={analysis.result.class_subject_rates}
                      columns={classColumns}
                      pagination={{ pageSize: 10 }}
                    />
                  ) : (
                    <Empty description="暂无数据" />
                  )}
                </Spin>
              </Card>
            </Col>
          </Row>
        </Space>
      </div>
    </div>
  );
}

