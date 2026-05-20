import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { useAppStore } from "@/store/useAppStore";

export function SettingsPage() {
  const user = useAppStore((s) => s.user);
  const theme = useAppStore((s) => s.theme);

  return (
    <div className="space-y-6 max-w-2xl">
      <h1 className="text-2xl font-bold">Settings</h1>

      <Card className="glass border-white/10">
        <CardHeader>
          <CardTitle>Profile</CardTitle>
          <CardDescription>Your account information</CardDescription>
        </CardHeader>
        <CardContent className="space-y-2 text-sm">
          <p>
            <span className="text-muted-foreground">Email:</span> {user?.email}
          </p>
          <p>
            <span className="text-muted-foreground">Name:</span>{" "}
            {user?.full_name || "—"}
          </p>
        </CardContent>
      </Card>

      <Card className="glass border-white/10">
        <CardHeader>
          <CardTitle>Appearance</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-muted-foreground">
            Current theme: <span className="text-foreground capitalize">{theme}</span>
          </p>
          <p className="text-xs text-muted-foreground mt-2">
            Toggle via the header sun/moon icon.
          </p>
        </CardContent>
      </Card>

      <Card className="glass border-white/10">
        <CardHeader>
          <CardTitle>API Keys</CardTitle>
          <CardDescription>Never stored in the browser</CardDescription>
        </CardHeader>
        <CardContent className="text-sm text-muted-foreground">
          Configure GROQ_API_KEY, GEMINI_API_KEY, and integration keys in backend/.env
        </CardContent>
      </Card>
    </div>
  );
}
