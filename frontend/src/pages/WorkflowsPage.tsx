import { useEffect, useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { apiRequest } from "@/services/api";
import { cn } from "@/lib/utils";

interface Workflow {
  id: number;
  title: string;
  prompt: string;
  status: string;
  created_at: string;
}

const statusColors: Record<string, string> = {
  completed: "bg-green-500/20 text-green-400",
  running: "bg-blue-500/20 text-blue-400",
  failed: "bg-red-500/20 text-red-400",
  pending: "bg-amber-500/20 text-amber-400",
};

export function WorkflowsPage() {
  const [workflows, setWorkflows] = useState<Workflow[]>([]);

  useEffect(() => {
    apiRequest<Workflow[]>("/api/v1/workflows")
      .then((r) => setWorkflows(r.data))
      .catch(console.error);
  }, []);

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Workflow History</h1>
      <div className="space-y-3">
        {workflows.map((w) => (
          <Card key={w.id} className="glass border-white/10">
            <CardHeader className="pb-2 flex flex-row items-center justify-between">
              <CardTitle className="text-base">{w.title}</CardTitle>
              <span
                className={cn(
                  "text-xs px-2 py-1 rounded-full",
                  statusColors[w.status] || statusColors.pending
                )}
              >
                {w.status}
              </span>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-muted-foreground line-clamp-2">{w.prompt}</p>
              <p className="text-xs text-muted-foreground mt-2">
                {new Date(w.created_at).toLocaleString()}
              </p>
            </CardContent>
          </Card>
        ))}
        {workflows.length === 0 && (
          <p className="text-muted-foreground text-center py-12">
            No workflows yet. Start a conversation in the Assistant.
          </p>
        )}
      </div>
    </div>
  );
}
