import { useEffect, useState } from "react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { apiRequest } from "@/services/api";

interface Tool {
  name: string;
  description: string;
}

const PROVIDERS = [
  { id: "google", name: "Google Workspace", desc: "Calendar, Gmail, Docs" },
  { id: "notion", name: "Notion", desc: "Pages and databases" },
  { id: "slack", name: "Slack", desc: "Team notifications" },
  { id: "zapier", name: "Zapier", desc: "Webhook automations" },
];

export function IntegrationsPage() {
  const [tools, setTools] = useState<Tool[]>([]);

  useEffect(() => {
    apiRequest<Tool[]>("/api/v1/integrations/tools")
      .then((r) => setTools(r.data))
      .catch(console.error);
  }, []);

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Integrations</h1>

      <div className="grid md:grid-cols-2 gap-4">
        {PROVIDERS.map((p) => (
          <Card key={p.id} className="glass border-white/10">
            <CardHeader>
              <CardTitle className="text-base">{p.name}</CardTitle>
              <CardDescription>{p.desc}</CardDescription>
            </CardHeader>
            <CardContent>
              <p className="text-xs text-muted-foreground">
                Configure via .env or OAuth in Settings. Mock mode works without keys.
              </p>
            </CardContent>
          </Card>
        ))}
      </div>

      <Card className="glass border-white/10">
        <CardHeader>
          <CardTitle className="text-lg">Available Tools</CardTitle>
        </CardHeader>
        <CardContent className="grid sm:grid-cols-2 gap-2">
          {tools.map((t) => (
            <div key={t.name} className="glass rounded-lg p-3 text-sm">
              <p className="font-mono text-primary">{t.name}</p>
              <p className="text-muted-foreground text-xs mt-1">{t.description}</p>
            </div>
          ))}
        </CardContent>
      </Card>
    </div>
  );
}
