import { create } from "zustand";
import { persist } from "zustand/middleware";

export interface ChatMessage {
  id: string;
  role: "user" | "assistant" | "system";
  content: string;
  timestamp: number;
}

export interface WorkflowStepEvent {
  step: string;
  success?: boolean;
  message?: string;
  error?: string;
}

export interface ExecutionLog {
  id: string;
  message: string;
  level: string;
  timestamp: number;
}

interface AppState {
  theme: "dark" | "light";
  user: { id: number; email: string; full_name: string | null } | null;
  accessToken: string | null;
  messages: ChatMessage[];
  activeWorkflowId: number | null;
  workflowPlan: Record<string, unknown> | null;
  stepEvents: WorkflowStepEvent[];
  executionLogs: ExecutionLog[];
  isStreaming: boolean;

  setTheme: (theme: "dark" | "light") => void;
  toggleTheme: () => void;
  setAuth: (user: AppState["user"], token: string) => void;
  logout: () => void;
  addMessage: (msg: Omit<ChatMessage, "id" | "timestamp">) => void;
  appendAssistant: (content: string) => void;
  setStreaming: (v: boolean) => void;
  setWorkflowPlan: (plan: Record<string, unknown> | null) => void;
  addStepEvent: (e: WorkflowStepEvent) => void;
  addLog: (message: string, level?: string) => void;
  clearWorkflowState: () => void;
}

export const useAppStore = create<AppState>()(
  persist(
    (set, get) => ({
      theme: "dark",
      user: null,
      accessToken: null,
      messages: [],
      activeWorkflowId: null,
      workflowPlan: null,
      stepEvents: [],
      executionLogs: [],
      isStreaming: false,

      setTheme: (theme) => {
        document.documentElement.classList.toggle("light", theme === "light");
        set({ theme });
      },
      toggleTheme: () => {
        const next = get().theme === "dark" ? "light" : "dark";
        get().setTheme(next);
      },
      setAuth: (user, token) => {
        localStorage.setItem("access_token", token);
        set({ user, accessToken: token });
      },
      logout: () => {
        localStorage.removeItem("access_token");
        set({ user: null, accessToken: null, messages: [] });
      },
      addMessage: (msg) =>
        set((s) => ({
          messages: [
            ...s.messages,
            { ...msg, id: crypto.randomUUID(), timestamp: Date.now() },
          ],
        })),
      appendAssistant: (content) => {
        const msgs = get().messages;
        const last = msgs[msgs.length - 1];
        if (last?.role === "assistant") {
          set({
            messages: msgs.slice(0, -1).concat({
              ...last,
              content: last.content + content,
            }),
          });
        } else {
          get().addMessage({ role: "assistant", content });
        }
      },
      setStreaming: (isStreaming) => set({ isStreaming }),
      setWorkflowPlan: (workflowPlan) => set({ workflowPlan }),
      addStepEvent: (e) =>
        set((s) => ({ stepEvents: [...s.stepEvents, e] })),
      addLog: (message, level = "info") =>
        set((s) => ({
          executionLogs: [
            ...s.executionLogs,
            { id: crypto.randomUUID(), message, level, timestamp: Date.now() },
          ],
        })),
      clearWorkflowState: () =>
        set({
          workflowPlan: null,
          stepEvents: [],
          executionLogs: [],
          activeWorkflowId: null,
        }),
    }),
    {
      name: "do-it-for-me",
      partialize: (s) => ({
        theme: s.theme,
        user: s.user,
        accessToken: s.accessToken,
      }),
    }
  )
);

// Init theme on load
const stored = localStorage.getItem("do-it-for-me");
if (stored) {
  try {
    const parsed = JSON.parse(stored);
    if (parsed.state?.theme === "light") {
      document.documentElement.classList.add("light");
    }
  } catch {
    /* ignore */
  }
}
