import { useRef, useState } from "react";
import { Send, Loader2, CheckCircle2, XCircle, Wrench } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { streamChat } from "@/services/api";
import { useAppStore } from "@/store/useAppStore";
import { cn } from "@/lib/utils";

const SAMPLES = [
  "Schedule a client meeting tomorrow at 4 PM, send an agenda email, and create a project summary document.",
  "Schedule an interview tomorrow and email the candidate.",
  "Create a project report from today's meeting notes and export as PDF.",
];

export function ChatPage() {
  const [input, setInput] = useState("");
  const scrollRef = useRef<HTMLDivElement>(null);
  const {
    messages,
    addMessage,
    appendAssistant,
    isStreaming,
    setStreaming,
    workflowPlan,
    setWorkflowPlan,
    stepEvents,
    addStepEvent,
    executionLogs,
    addLog,
    clearWorkflowState,
  } = useAppStore();

  const send = async (text: string) => {
    if (!text.trim() || isStreaming) return;
    clearWorkflowState();
    addMessage({ role: "user", content: text });
    setInput("");
    setStreaming(true);
    addMessage({ role: "assistant", content: "" });

    try {
      await streamChat(text, (event) => {
        switch (event.type) {
          case "token":
            appendAssistant(String((event.data as { content?: string }).content || ""));
            break;
          case "plan":
            setWorkflowPlan(event.data as Record<string, unknown>);
            addLog("Workflow plan generated");
            break;
          case "step_start":
            addLog(`Starting: ${(event.data as { action?: string }).action}`);
            break;
          case "step_done":
            addStepEvent(event.data as { step: string; success?: boolean; message?: string });
            break;
          case "log":
            addLog(String((event.data as { message?: string }).message || ""));
            break;
          case "done":
            addLog("Workflow completed", "success");
            break;
          case "error":
            addLog(String((event.data as { message?: string }).message || "Error"), "error");
            break;
        }
        scrollRef.current?.scrollIntoView({ behavior: "smooth" });
      });
    } catch (e) {
      appendAssistant(`Error: ${e instanceof Error ? e.message : "Failed"}`);
    } finally {
      setStreaming(false);
    }
  };

  return (
    <div className="grid lg:grid-cols-3 gap-6 h-[calc(100vh-8rem)]">
      <div className="lg:col-span-2 flex flex-col glass rounded-xl border border-white/10">
        <div className="flex-1 overflow-y-auto p-4 space-y-4">
          {messages.length === 0 && (
            <div className="text-center py-12 text-muted-foreground">
              <p className="mb-4">Tell me what to do — I'll handle the rest.</p>
              <div className="flex flex-wrap gap-2 justify-center">
                {SAMPLES.map((s) => (
                  <button
                    key={s}
                    onClick={() => send(s)}
                    className="text-xs glass-hover rounded-lg px-3 py-2 max-w-xs text-left"
                  >
                    {s.slice(0, 60)}...
                  </button>
                ))}
              </div>
            </div>
          )}
          {messages.map((m) => (
            <div
              key={m.id}
              className={cn(
                "max-w-[85%] rounded-xl px-4 py-3 text-sm animate-slide-up",
                m.role === "user"
                  ? "ml-auto bg-primary/20 border border-primary/30"
                  : "mr-auto glass border border-white/10"
              )}
            >
              {m.content || (isStreaming && m.role === "assistant" ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : null)}
            </div>
          ))}
          <div ref={scrollRef} />
        </div>
        <form
          className="p-4 border-t border-white/10 flex gap-2"
          onSubmit={(e) => {
            e.preventDefault();
            send(input);
          }}
        >
          <Input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Schedule a meeting, send emails, create documents..."
            disabled={isStreaming}
          />
          <Button type="submit" disabled={isStreaming}>
            {isStreaming ? <Loader2 className="h-4 w-4 animate-spin" /> : <Send className="h-4 w-4" />}
          </Button>
        </form>
      </div>

      <div className="space-y-4 overflow-y-auto">
        {workflowPlan && (
          <Card className="glass border-white/10">
            <CardHeader className="pb-2">
              <CardTitle className="text-sm flex items-center gap-2">
                <Wrench className="h-4 w-4" /> Workflow Plan
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-2">
              {(workflowPlan.workflow as Array<{ step: string; params?: object }>)?.map(
                (s, i) => (
                  <div key={i} className="text-xs glass rounded p-2">
                    <span className="text-primary font-mono">{s.step}</span>
                    <pre className="text-muted-foreground mt-1 overflow-x-auto">
                      {JSON.stringify(s.params || {}, null, 2)}
                    </pre>
                  </div>
                )
              )}
            </CardContent>
          </Card>
        )}

        <Card className="glass border-white/10">
          <CardHeader className="pb-2">
            <CardTitle className="text-sm">Execution Timeline</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2 max-h-48 overflow-y-auto">
            {stepEvents.map((s, i) => (
              <div key={i} className="flex items-start gap-2 text-xs">
                {s.success ? (
                  <CheckCircle2 className="h-4 w-4 text-green-400 shrink-0" />
                ) : (
                  <XCircle className="h-4 w-4 text-red-400 shrink-0" />
                )}
                <span>{s.step}: {s.message || s.error}</span>
              </div>
            ))}
            {stepEvents.length === 0 && (
              <p className="text-xs text-muted-foreground">Steps appear here during execution</p>
            )}
          </CardContent>
        </Card>

        <Card className="glass border-white/10">
          <CardHeader className="pb-2">
            <CardTitle className="text-sm">Live Logs</CardTitle>
          </CardHeader>
          <CardContent className="space-y-1 max-h-40 overflow-y-auto font-mono text-xs">
            {executionLogs.map((l) => (
              <p key={l.id} className={l.level === "error" ? "text-red-400" : "text-muted-foreground"}>
                [{new Date(l.timestamp).toLocaleTimeString()}] {l.message}
              </p>
            ))}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
