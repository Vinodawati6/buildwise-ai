"use client";

import React, { useEffect, useState } from "react";
import { Bot, Send, User } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { AuthRequiredState, Badge, Card, DisclaimerBanner } from "@/components/ui";
import { useAuthProject } from "@/context/AuthProjectContext";
import { apiFetch } from "@/lib/api";

const SAMPLE_PROMPTS = [
  "Can I build a 3-bedroom house within ₹35 lakh?",
  "Which kitchen direction is traditionally preferred according to Vastu?",
  "How much cement is required for my project?",
  "Is buying a flat better than constructing a house?",
  "What should I purchase during the foundation stage?",
  "How can I reduce construction expenses?",
];

export default function AssistantPage() {
  const { user, activeProject, loading } = useAuthProject();
  const [language, setLanguage] = useState("en");
  const [input, setInput] = useState("");
  const [messages, setMessages] = useState<any[]>([]);
  const [sending, setSending] = useState(false);

  useEffect(() => {
    if (!user) return;
    const qs = activeProject ? `?project_id=${activeProject.id}` : "";
    apiFetch<any[]>(`/assistant/history${qs}`)
      .then(setMessages)
      .catch(() => {});
  }, [user, activeProject]);

  if (!loading && !user) {
    return (
      <AppShell title="BuildWise AI Architect">
        <AuthRequiredState moduleName="BuildWise AI Architect" />
      </AppShell>
    );
  }

  const sendMessage = async (textOverride?: string) => {
    const text = (textOverride ?? input).trim();
    if (!text) return;
    setInput("");
    setMessages((prev) => [...prev, { role: "user", message: text, language }]);
    setSending(true);
    try {
      const res = await apiFetch<{ reply: string; sources: string[]; provider_mode: string }>("/assistant/chat", {
        method: "POST",
        body: JSON.stringify({
          project_id: activeProject?.id || null,
          message: text,
          language,
        }),
      });
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          message: res.reply,
          sources: res.sources,
          provider_mode: res.provider_mode,
        },
      ]);
    } finally {
      setSending(false);
    }
  };

  return (
    <AppShell
      title="BuildWise AI Architect"
      subtitle="Project-aware RAG construction assistant in English, Kannada (ಕನ್ನಡ) & Hindi (हिन्दी)"
    >
      <div className="space-y-4">
        <DisclaimerBanner text="BuildWise AI Architect distinguishes between general construction knowledge, indicative project estimates, and mandatory licensed structural/legal engineering advice." />

        <div className="grid gap-5 lg:grid-cols-12">
          <Card className="p-4 lg:col-span-4 space-y-4">
            <div>
              <div className="text-xs font-bold text-slate-900">Response Language</div>
              <div className="mt-2 flex flex-wrap gap-2">
                {[
                  { code: "en", label: "English" },
                  { code: "kn", label: "ಕನ್ನಡ" },
                  { code: "hi", label: "हिन्दी" },
                ].map((l) => (
                  <button
                    key={l.code}
                    onClick={() => setLanguage(l.code)}
                    className={`rounded-xl px-3 py-1.5 text-xs font-semibold ${
                      language === l.code ? "bg-navy-900 text-white" : "border border-slate-200 text-slate-700"
                    }`}
                  >
                    {l.label}
                  </button>
                ))}
              </div>
            </div>

            <div>
              <div className="text-xs font-bold text-slate-900">Suggested Construction Questions</div>
              <div className="mt-2 space-y-1.5">
                {SAMPLE_PROMPTS.map((q) => (
                  <button
                    key={q}
                    onClick={() => sendMessage(q)}
                    className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-left text-xs text-slate-700 hover:border-emerald-400 hover:bg-emerald-50/40 transition"
                  >
                    {q}
                  </button>
                ))}
              </div>
            </div>
          </Card>

          <Card className="flex h-[560px] flex-col lg:col-span-8">
            <div className="border-b border-slate-200 px-5 py-3 flex items-center justify-between text-xs">
              <span className="font-bold text-slate-900 flex items-center gap-2">
                <Bot className="h-4 w-4 text-emerald-600" />
                {activeProject ? `Context: ${activeProject.project_name} (${activeProject.city})` : "General Construction Mode"}
              </span>
              <Badge tone="blue">RAG Grounded</Badge>
            </div>

            <div className="flex-1 space-y-4 overflow-y-auto p-5">
              {messages.length === 0 && (
                <div className="py-16 text-center text-xs text-slate-500">
                  Ask any question about your budget, cement/steel quantities, Vastu, flat vs house, or construction stages.
                </div>
              )}
              {messages.map((m, i) => (
                <div
                  key={i}
                  className={`flex gap-3 ${m.role === "user" ? "justify-end" : "justify-start"}`}
                >
                  {m.role === "assistant" && (
                    <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-xl bg-navy-900 text-emerald-400">
                      <Bot className="h-4 w-4" />
                    </div>
                  )}
                  <div
                    className={`max-w-[80%] rounded-2xl px-4 py-3 text-xs leading-relaxed whitespace-pre-wrap ${
                      m.role === "user"
                        ? "bg-navy-900 text-white"
                        : "border border-slate-200 bg-slate-50 text-slate-800"
                    }`}
                  >
                    {m.message}
                    {m.sources && m.sources.length > 0 && (
                      <div className="mt-2 border-t border-slate-200 pt-1.5 text-[10px] text-slate-500">
                        Sources: {m.sources.join(", ")} | Engine: {m.provider_mode}
                      </div>
                    )}
                  </div>
                  {m.role === "user" && (
                    <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-xl bg-emerald-100 text-emerald-800">
                      <User className="h-4 w-4" />
                    </div>
                  )}
                </div>
              ))}
            </div>

            <form
              onSubmit={(e) => {
                e.preventDefault();
                sendMessage();
              }}
              className="flex gap-2 border-t border-slate-200 p-4"
            >
              <input
                value={input}
                onChange={(e) => setInput(e.target.value)}
                placeholder="Ask BuildWise AI Architect..."
                className="flex-1 rounded-xl border border-slate-300 px-4 py-2.5 text-xs outline-none focus:border-emerald-500"
              />
              <button
                type="submit"
                disabled={sending || !input.trim()}
                className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-500 px-5 py-2.5 text-xs font-bold text-navy-950 hover:bg-emerald-400 disabled:opacity-40"
              >
                <Send className="h-3.5 w-3.5" />
                {sending ? "Thinking..." : "Send"}
              </button>
            </form>
          </Card>
        </div>
      </div>
    </AppShell>
  );
}
