"use client";

import React, { useEffect, useState } from "react";
import { AlertCircle, CalendarDays, FileUp, Plus, Users, Wrench } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { AuthRequiredState, Badge, Card } from "@/components/ui";
import { useAuthProject } from "@/context/AuthProjectContext";
import { apiFetch, formatCompactINR, formatINR } from "@/lib/api";

export default function ProjectManagerPage() {
  const { user, activeProject, loading } = useAuthProject();
  const [pm, setPm] = useState<any>(null);
  const [tab, setTab] = useState<"gantt" | "expenses" | "diary" | "contractors" | "docs">("gantt");

  const [expForm, setExpForm] = useState({ category: "Cement & Steel", description: "", vendor_name: "", planned_amount_inr: 50000, actual_amount_inr: 48500 });
  const [diaryForm, setDiaryForm] = useState({ weather: "Clear", workers_on_site: 10, work_completed: "", materials_received: "", issues_delays: "" });
  const [docTitle, setDocTitle] = useState("");
  const [docCat, setDocCat] = useState("Drawing");
  const [docFile, setDocFile] = useState<File | null>(null);

  const loadPM = async () => {
    if (!activeProject) return;
    const data = await apiFetch(`/pm/project/${activeProject.id}`);
    setPm(data);
  };

  useEffect(() => {
    loadPM().catch(() => {});
  }, [activeProject]);

  if (!loading && !user) {
    return (
      <AppShell title="Construction Project Manager">
        <AuthRequiredState moduleName="Construction Project Manager" />
      </AppShell>
    );
  }

  const updateTask = async (taskId: number, patch: any) => {
    await apiFetch(`/pm/tasks/${taskId}`, {
      method: "PUT",
      body: JSON.stringify(patch),
    });
    await loadPM();
  };

  const addExpense = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!activeProject) return;
    await apiFetch("/pm/expenses", {
      method: "POST",
      body: JSON.stringify({ project_id: activeProject.id, ...expForm }),
    });
    setExpForm({ ...expForm, description: "" });
    await loadPM();
  };

  const addDiary = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!activeProject) return;
    await apiFetch("/pm/diary", {
      method: "POST",
      body: JSON.stringify({ project_id: activeProject.id, ...diaryForm }),
    });
    setDiaryForm({ ...diaryForm, work_completed: "", materials_received: "", issues_delays: "" });
    await loadPM();
  };

  const uploadDoc = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!activeProject || !docFile) return;
    const fd = new FormData();
    fd.append("project_id", String(activeProject.id));
    fd.append("title", docTitle || docFile.name);
    fd.append("category", docCat);
    fd.append("file", docFile);
    await apiFetch("/pm/documents/upload", { method: "POST", body: fd });
    setDocTitle("");
    setDocFile(null);
    await loadPM();
  };

  const summary = pm?.summary;

  return (
    <AppShell
      title="Complete Construction Project Manager"
      subtitle="25-stage dynamic schedule, Gantt timeline, delay auto-ripple, expenses, site diary & documents"
    >
      <div className="space-y-6">
        {summary && (
          <div className="grid gap-4 sm:grid-cols-4">
            <Card className="p-4">
              <div className="text-xs text-slate-500">Overall Completion</div>
              <div className="mt-1 text-2xl font-extrabold text-emerald-600">{summary.overall_progress_pct}%</div>
              <div className="text-[11px] text-slate-500">{summary.completed_stages} / {summary.total_stages} stages done</div>
            </Card>
            <Card className="p-4">
              <div className="text-xs text-slate-500">Allocated Schedule Budget</div>
              <div className="mt-1 text-xl font-extrabold text-navy-900">{formatCompactINR(summary.total_allocated_inr)}</div>
            </Card>
            <Card className="p-4">
              <div className="text-xs text-slate-500">Actual Recorded Spend</div>
              <div className="mt-1 text-xl font-extrabold text-sky-700">{formatCompactINR(summary.total_spent_inr)}</div>
            </Card>
            <Card className="p-4">
              <div className="text-xs text-slate-500">Active Delay Alerts</div>
              <div className="mt-1 text-2xl font-extrabold text-amber-600">{summary.delay_alerts?.length || 0}</div>
              <div className="text-[11px] text-slate-500">Auto-shifts dependent stages</div>
            </Card>
          </div>
        )}

        {summary?.delay_alerts?.length > 0 && (
          <div className="flex items-center gap-2 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-xs text-rose-800">
            <AlertCircle className="h-4 w-4 shrink-0" />
            <span>
              <strong>Delay Notification:</strong> {summary.delay_alerts.map((d: any) => `Stage ${d.stage_number} (${d.title}: +${d.delay_days}d -> ends ${d.new_end_date})`).join(" | ")}
            </span>
          </div>
        )}

        <div className="flex flex-wrap gap-2">
          {[
            ["gantt", "25-Stage Schedule & Gantt"],
            ["expenses", "Budget vs Actual Expenses"],
            ["diary", "Daily Site Diary"],
            ["contractors", "Contractors"],
            ["docs", "Documents"],
          ].map(([k, label]) => (
            <button
              key={k}
              onClick={() => setTab(k as any)}
              className={`rounded-xl px-4 py-2 text-xs font-semibold transition ${
                tab === k ? "bg-navy-900 text-white" : "border border-slate-200 bg-white text-slate-700"
              }`}
            >
              {label}
            </button>
          ))}
        </div>

        {tab === "gantt" && pm && (
          <Card className="p-5 overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-200 text-slate-500">
                  <th className="py-2 pr-3">Stage</th>
                  <th className="py-2 pr-3">Phase</th>
                  <th className="py-2 pr-3">Dates</th>
                  <th className="py-2 pr-3">Timeline Bar</th>
                  <th className="py-2 pr-3">Progress %</th>
                  <th className="py-2 pr-3">Delay (Days)</th>
                  <th className="py-2">Status</th>
                </tr>
              </thead>
              <tbody>
                {pm.tasks.map((t: any) => (
                  <tr key={t.id} className="border-b border-slate-100">
                    <td className="py-2.5 pr-3 font-semibold text-slate-900">
                      {t.stage_number}. {t.title}
                    </td>
                    <td className="py-2.5 pr-3 text-slate-500">{t.phase_group}</td>
                    <td className="py-2.5 pr-3 whitespace-nowrap text-[11px]">{t.start_date} → {t.end_date}</td>
                    <td className="py-2.5 pr-3 w-40">
                      <div className="h-3 w-full rounded-full bg-slate-100 overflow-hidden">
                        <div
                          className={`h-full rounded-full ${t.status === "delayed" ? "bg-amber-500" : "bg-emerald-500"}`}
                          style={{ width: `${t.progress_pct}%` }}
                        />
                      </div>
                    </td>
                    <td className="py-2.5 pr-3">
                      <input
                        type="range"
                        min={0}
                        max={100}
                        step={10}
                        value={t.progress_pct}
                        onChange={(e) => updateTask(t.id, { progress_pct: Number(e.target.value) })}
                        className="w-20"
                      />
                      <span className="ml-1 font-bold">{t.progress_pct}%</span>
                    </td>
                    <td className="py-2.5 pr-3">
                      <input
                        type="number"
                        min={0}
                        max={90}
                        defaultValue={t.delay_days}
                        onBlur={(e) => {
                          const val = Number(e.target.value);
                          if (val !== t.delay_days) updateTask(t.id, { delay_days: val });
                        }}
                        className="w-14 rounded-lg border border-slate-300 px-2 py-1 text-center"
                      />
                    </td>
                    <td className="py-2.5">
                      <Badge tone={t.status === "completed" ? "emerald" : t.status === "delayed" ? "amber" : "slate"}>
                        {t.status}
                      </Badge>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </Card>
        )}

        {tab === "expenses" && pm && (
          <div className="grid gap-6 lg:grid-cols-12">
            <Card className="p-5 lg:col-span-4">
              <form onSubmit={addExpense} className="space-y-3 text-xs">
                <div className="font-bold text-slate-900">Record Construction Expense</div>
                <input required placeholder="Category" value={expForm.category} onChange={(e) => setExpForm({ ...expForm, category: e.target.value })} className="w-full rounded-xl border border-slate-300 px-3 py-2" />
                <input required placeholder="Description" value={expForm.description} onChange={(e) => setExpForm({ ...expForm, description: e.target.value })} className="w-full rounded-xl border border-slate-300 px-3 py-2" />
                <input placeholder="Vendor" value={expForm.vendor_name} onChange={(e) => setExpForm({ ...expForm, vendor_name: e.target.value })} className="w-full rounded-xl border border-slate-300 px-3 py-2" />
                <input type="number" placeholder="Planned (INR)" value={expForm.planned_amount_inr} onChange={(e) => setExpForm({ ...expForm, planned_amount_inr: Number(e.target.value) })} className="w-full rounded-xl border border-slate-300 px-3 py-2" />
                <input type="number" required placeholder="Actual Paid (INR)" value={expForm.actual_amount_inr} onChange={(e) => setExpForm({ ...expForm, actual_amount_inr: Number(e.target.value) })} className="w-full rounded-xl border border-slate-300 px-3 py-2" />
                <button type="submit" className="w-full rounded-xl bg-navy-900 py-2.5 font-bold text-white">Add Expense</button>
              </form>
            </Card>
            <Card className="p-5 lg:col-span-8">
              <div className="text-sm font-bold text-slate-900 mb-3">Expense Ledger ({pm.expenses.length})</div>
              <div className="space-y-2 text-xs">
                {pm.expenses.map((e: any) => (
                  <div key={e.id} className="flex items-center justify-between rounded-xl border border-slate-100 bg-slate-50 px-3.5 py-2.5">
                    <div>
                      <div className="font-bold text-slate-900">{e.description}</div>
                      <div className="text-[11px] text-slate-500">{e.category} • {e.vendor_name} • {e.expense_date}</div>
                    </div>
                    <div className="text-right">
                      <div className="font-bold text-navy-900">{formatINR(e.actual_amount_inr)}</div>
                      <div className="text-[11px] text-slate-400">Planned: {formatINR(e.planned_amount_inr)}</div>
                    </div>
                  </div>
                ))}
              </div>
            </Card>
          </div>
        )}

        {tab === "diary" && pm && (
          <div className="grid gap-6 lg:grid-cols-12">
            <Card className="p-5 lg:col-span-5">
              <form onSubmit={addDiary} className="space-y-3 text-xs">
                <div className="flex items-center gap-1.5 font-bold text-slate-900"><CalendarDays className="h-4 w-4 text-emerald-600" /> Log Daily Site Diary</div>
                <div className="grid grid-cols-2 gap-2">
                  <input placeholder="Weather" value={diaryForm.weather} onChange={(e) => setDiaryForm({ ...diaryForm, weather: e.target.value })} className="rounded-xl border border-slate-300 px-3 py-2" />
                  <input type="number" placeholder="Workers" value={diaryForm.workers_on_site} onChange={(e) => setDiaryForm({ ...diaryForm, workers_on_site: Number(e.target.value) })} className="rounded-xl border border-slate-300 px-3 py-2" />
                </div>
                <textarea required rows={3} placeholder="Work completed today..." value={diaryForm.work_completed} onChange={(e) => setDiaryForm({ ...diaryForm, work_completed: e.target.value })} className="w-full rounded-xl border border-slate-300 px-3 py-2" />
                <input placeholder="Materials received" value={diaryForm.materials_received} onChange={(e) => setDiaryForm({ ...diaryForm, materials_received: e.target.value })} className="w-full rounded-xl border border-slate-300 px-3 py-2" />
                <input placeholder="Issues / Delays" value={diaryForm.issues_delays} onChange={(e) => setDiaryForm({ ...diaryForm, issues_delays: e.target.value })} className="w-full rounded-xl border border-slate-300 px-3 py-2" />
                <button type="submit" className="w-full rounded-xl bg-emerald-500 py-2.5 font-bold text-navy-950">Save Diary Entry</button>
              </form>
            </Card>
            <Card className="p-5 lg:col-span-7 space-y-2.5 text-xs">
              <div className="font-bold text-slate-900">Site Diary Log</div>
              {pm.diary_entries.map((d: any) => (
                <div key={d.id} className="rounded-xl border border-slate-200 p-3">
                  <div className="flex justify-between font-bold text-navy-900">
                    <span>{d.entry_date}</span>
                    <span>{d.weather} • {d.workers_on_site} Workers</span>
                  </div>
                  <p className="mt-1 text-slate-700">{d.work_completed}</p>
                  {d.materials_received && <p className="text-[11px] text-emerald-700">Materials: {d.materials_received}</p>}
                  {d.issues_delays && <p className="text-[11px] text-rose-600">Issues: {d.issues_delays}</p>}
                </div>
              ))}
            </Card>
          </div>
        )}

        {tab === "contractors" && pm && (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {pm.contractors.map((c: any) => (
              <Card key={c.id} className="p-4 text-xs space-y-1.5">
                <div className="flex items-center gap-2 font-bold text-slate-900"><Wrench className="h-3.5 w-3.5 text-emerald-600" /> {c.name}</div>
                <div className="text-sky-700 font-semibold">{c.specialty}</div>
                <div className="text-slate-500">{c.company_name} • {c.city}</div>
                <div className="text-slate-600">{c.phone}</div>
                <div className="font-bold text-navy-900">Contract: {formatCompactINR(c.contract_value_inr)}</div>
              </Card>
            ))}
          </div>
        )}

        {tab === "docs" && pm && (
          <div className="grid gap-6 lg:grid-cols-12">
            <Card className="p-5 lg:col-span-4">
              <form onSubmit={uploadDoc} className="space-y-3 text-xs">
                <div className="flex items-center gap-1.5 font-bold text-slate-900"><FileUp className="h-4 w-4 text-emerald-600" /> Upload Project Document</div>
                <input placeholder="Document Title" value={docTitle} onChange={(e) => setDocTitle(e.target.value)} className="w-full rounded-xl border border-slate-300 px-3 py-2" />
                <select value={docCat} onChange={(e) => setDocCat(e.target.value)} className="w-full rounded-xl border border-slate-300 px-3 py-2">
                  <option>Drawing</option><option>Land Deed</option><option>Soil Report</option><option>Approval</option><option>Invoice</option>
                </select>
                <input type="file" onChange={(e) => setDocFile(e.target.files?.[0] || null)} className="w-full text-xs" />
                <button type="submit" disabled={!docFile} className="w-full rounded-xl bg-navy-900 py-2.5 font-bold text-white disabled:opacity-40">Upload Securely</button>
              </form>
            </Card>
            <Card className="p-5 lg:col-span-8 space-y-2 text-xs">
              <div className="font-bold text-slate-900">Uploaded Documents ({pm.documents.length})</div>
              {pm.documents.map((doc: any) => (
                <div key={doc.id} className="flex items-center justify-between rounded-xl border border-slate-200 px-3.5 py-2.5">
                  <div>
                    <div className="font-bold text-slate-900">{doc.title}</div>
                    <div className="text-[11px] text-slate-500">{doc.category} • {doc.file_name} ({(doc.file_size_bytes / 1024).toFixed(1)} KB)</div>
                  </div>
                  <Badge tone="slate">{doc.uploaded_at.slice(0, 10)}</Badge>
                </div>
              ))}
            </Card>
          </div>
        )}
      </div>
    </AppShell>
  );
}
