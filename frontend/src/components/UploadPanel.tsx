import { useState } from "react";
import { InboxOutlined, DownloadOutlined } from "@ant-design/icons";
import type { UploadProps } from "antd";
import { Button } from "@/components/ui/button";
import { useDownloadTemplate, useUploadExam } from "@/hooks/useExamData";
import { ExamAnalysisResponse } from "@/api/grade";
import {
  Alert,
  DatePicker,
  Form,
  Input,
  Space,
  Typography,
  Upload,
  message
} from "antd";
import type dayjs from "dayjs";

const { Title, Text } = Typography;

interface UploadPanelProps {
  onUploaded: (response: ExamAnalysisResponse) => void;
}

interface UploadFormValues {
  examName: string;
  examDate?: dayjs.Dayjs;
  description?: string;
}

export function UploadPanel({ onUploaded }: UploadPanelProps) {
  const [form] = Form.useForm<UploadFormValues>();
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const uploadMutation = useUploadExam();
  const downloadMutation = useDownloadTemplate();

  const uploadProps: UploadProps = {
    maxCount: 1,
    accept: ".xlsx",
    multiple: false,
    beforeUpload: file => {
      setSelectedFile(file);
      return false;
    },
    onRemove: () => {
      setSelectedFile(null);
    }
  };

  const handleSubmit = async (values: UploadFormValues) => {
    if (!selectedFile) {
      message.error("请先选择Excel文件");
      return;
    }

    uploadMutation.mutate(
      {
        examName: values.examName,
        examDate: values.examDate?.format("YYYY-MM-DD"),
        description: values.description,
        file: selectedFile
      },
      {
        onSuccess: response => {
          message.success("上传成功，统计数据已更新");
          onUploaded(response);
          form.resetFields();
          setSelectedFile(null);
        },
        onError: error => {
          message.error(error.message);
        }
      }
    );
  };

  const handleDownloadTemplate = async () => {
    try {
      const blob = await downloadMutation.mutateAsync();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "exam_template.xlsx";
      a.click();
      window.URL.revokeObjectURL(url);
      message.success("模板下载成功");
    } catch (error) {
      if (error instanceof Error) {
        message.error(error.message);
      }
    }
  };

  return (
    <div className="rounded-lg border border-dashed border-border bg-card p-6 shadow-sm">
      <Space direction="vertical" size="large" className="w-full">
        <div>
          <Title level={4}>导入考试成绩</Title>
          <Text type="secondary">上传Excel文件后系统会自动计算年级均分与班级一分四率。</Text>
        </div>

        <Form<UploadFormValues>
          layout="vertical"
          form={form}
          onFinish={handleSubmit}
          initialValues={{ examName: "期末考试" }}
        >
          <Form.Item
            label="考试名称"
            name="examName"
            rules={[{ required: true, message: "请输入考试名称" }]}
          >
            <Input placeholder="例如：2024春季期末考试" />
          </Form.Item>

          <Form.Item label="考试日期" name="examDate">
            <DatePicker className="w-full" placeholder="选择考试日期" format="YYYY-MM-DD" />
          </Form.Item>

          <Form.Item label="说明" name="description">
            <Input.TextArea rows={2} placeholder="补充备注信息（可选）" />
          </Form.Item>

          <Form.Item label="成绩Excel文件" required>
            <Upload.Dragger {...uploadProps} disabled={uploadMutation.isPending}>
              <p className="ant-upload-drag-icon">
                <InboxOutlined />
              </p>
              <p className="ant-upload-text">点击或拖拽Excel文件到此区域</p>
              <p className="ant-upload-hint">仅支持.xlsx格式，需包含年级、班级、姓名、语文、数学、英语、总分列。</p>
            </Upload.Dragger>
          </Form.Item>

          <Alert
            type="info"
            message="小提示"
            description="系统会自动剔除每个年级科目的第一名和最后两名进行平均分计算。"
            showIcon
          />

          <Space className="justify-end" style={{ width: "100%" }}>
            <Button
              type="button"
              variant="outline"
              onClick={handleDownloadTemplate}
              disabled={downloadMutation.isPending}
            >
              <DownloadOutlined className="mr-2" />
              下载模板
            </Button>
            <Button type="submit" disabled={uploadMutation.isPending}>
              {uploadMutation.isPending ? "上传中..." : "上传并分析"}
            </Button>
          </Space>
        </Form>
      </Space>
    </div>
  );
}

