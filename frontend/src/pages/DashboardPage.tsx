import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Activity, CheckCircle, Clock, Zap } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { apiRequest } from "@/services/api";

interface DashboardData {
  total_workflows: number;
  completed_workflows: number;
  workflows_this_week: number;
  success_rate: number;
  suggestions: string[];
}

export function DashboardPage() {
  const navigate = useNavigate();
  const [data, setData] = useState<DashboardData | null>(null);

  useEffect(() => {
    apiRequest<DashboardData>("/api/v1/analytics/dashboard")
      .then((r) => setData(r.data))
      .catch(console.error);
  }, []);

  const widgets = [
    {
      label: "Total Workflows",
      value: data?.total_workflows ?? 0,
      icon: Activity,
      color: "text-blue-400",
    },
    {
      label: "Completed",
      value: data?.completed_workflows ?? 0,
      icon: CheckCircle,
      color: "text-green-400",
    },
    {
      label: "This Week",
      value: data?.workflows_this_week ?? 0,
      icon: Clock,
      color: "text-amber-400",
    },
    {
      label: "Success Rate",
      value: `${data?.success_rate ?? 0}%`,
      icon: Zap,
      color: "text-primary",
    },
  ];

  return (
    <div className="space-y-6 animate-fade-in">
      <div>
        <h1 className="text-2xl font-bold">Dashboard</h1>
        <p className="text-muted-foreground">Your automation command center</p>
      </div>

      <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {widgets.map((w) => (
          <Card key={w.label} className="glass glass-hover border-white/10">
            <CardContent className="pt-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-xs text-muted-foreground">{w.label}</p>
                  <p className="text-2xl font-bold mt-1">{w.value}</p>
                </div>
                <w.icon className={`h-8 w-8 ${w.color} opacity-80`} />
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      <Card className="glass border-white/10">
        <CardHeader>
          <CardTitle className="text-lg">Suggested Workflows</CardTitle>
        </CardHeader>
        <CardContent className="space-y-3">
          {(data?.suggestions ?? []).map((s, i) => (
            <div
              key={i}
              className="flex items-center justify-between gap-4 glass rounded-lg p-3 text-sm"
            >
              <p className="flex-1">{s}</p>
              <Button size="sm" onClick={() => navigate("/chat", { state: { prompt: s } })}>
                Run
              </Button>
            </div>
          ))}
        </CardContent>
      </Card>
    </div>
  );
}
