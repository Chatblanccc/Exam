import { Badge } from "@/components/ui/badge";

interface RateBadgeProps {
  label: string;
  value: number;
  variant?: "high" | "excellent" | "pass" | "low";
}

const variantMap: Record<NonNullable<RateBadgeProps["variant"]>, string> = {
  high: "bg-green-500 text-white",
  excellent: "bg-emerald-500 text-white",
  pass: "bg-blue-500 text-white",
  low: "bg-red-500 text-white"
};

export function RateBadge({ label, value, variant = "pass" }: RateBadgeProps) {
  const percent = `${(value * 100).toFixed(1)}%`;
  return <Badge className={variantMap[variant]}>{`${label} ${percent}`}</Badge>;
}

