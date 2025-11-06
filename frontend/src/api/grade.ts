import { apiClient } from "./client";

export interface ExamRead {
  id: number;
  name: string;
  description?: string | null;
  exam_date?: string | null;
}

export interface GradeSubjectAverage {
  grade: string;
  subject: string;
  count: number;
  trimmed_count?: number | null;
  trimmed_average?: number | null;
  raw_average?: number | null;
}

export interface ClassSubjectRate {
  grade: string;
  class_name: string;
  subject: string;
  total: number;
  high_count: number;
  excellent_count: number;
  pass_count: number;
  low_count: number;
  high_rate: number;
  excellent_rate: number;
  pass_rate: number;
  low_rate: number;
  rank?: number | null;
}

export interface ExamAnalysisResult {
  grade_subject_averages: GradeSubjectAverage[];
  class_subject_rates: ClassSubjectRate[];
}

export interface ExamAnalysisResponse {
  exam: ExamRead;
  result: ExamAnalysisResult;
}

export interface UploadExamPayload {
  examName: string;
  file: File;
  examDate?: string;
  description?: string;
}

export async function uploadExamScores(payload: UploadExamPayload): Promise<ExamAnalysisResponse> {
  const formData = new FormData();
  formData.append("exam_name", payload.examName);
  formData.append("file", payload.file);

  if (payload.examDate) {
    formData.append("exam_date", payload.examDate);
  }
  if (payload.description) {
    formData.append("description", payload.description);
  }

  const { data } = await apiClient.post<ExamAnalysisResponse>("/exams/upload", formData, {
    headers: { "Content-Type": "multipart/form-data" }
  });
  return data;
}

export async function fetchExamAnalysis(examId: number): Promise<ExamAnalysisResponse> {
  const { data } = await apiClient.get<ExamAnalysisResponse>(`/exams/${examId}/analysis`);
  return data;
}

export async function fetchExams(): Promise<ExamRead[]> {
  const { data } = await apiClient.get<ExamRead[]>("/exams");
  return data;
}

export async function downloadTemplate(): Promise<Blob> {
  const response = await apiClient.get<ArrayBuffer>("/exams/template", {
    responseType: "arraybuffer"
  });
  return new Blob([response.data], {
    type: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
  });
}

