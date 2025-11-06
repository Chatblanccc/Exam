import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  ExamAnalysisResponse,
  ExamRead,
  UploadExamPayload,
  downloadTemplate,
  fetchExamAnalysis,
  fetchExams,
  uploadExamScores
} from "@/api/grade";

export function useExamList() {
  return useQuery<ExamRead[]>({
    queryKey: ["exams"],
    queryFn: fetchExams
  });
}

export function useExamAnalysis(examId?: number | null) {
  return useQuery<ExamAnalysisResponse>({
    queryKey: ["exam-analysis", examId],
    queryFn: () => fetchExamAnalysis(examId as number),
    enabled: Boolean(examId)
  });
}

export function useUploadExam() {
  const queryClient = useQueryClient();
  return useMutation<ExamAnalysisResponse, Error, UploadExamPayload>({
    mutationFn: uploadExamScores,
    onSuccess: response => {
      queryClient.setQueryData(["exam-analysis", response.exam.id], response);
      queryClient.invalidateQueries({ queryKey: ["exams"] });
    }
  });
}

export function useDownloadTemplate() {
  return useMutation<Blob, Error>({
    mutationFn: downloadTemplate
  });
}

