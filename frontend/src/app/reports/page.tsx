"use client";

import React, { useEffect, useState } from "react";
import { Download, FileSpreadsheet, FileText, Table } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { AuthRequiredState, Badge, Card, DisclaimerBanner } from "@/components/ui";
import { useAuthProject } from "@/context/AuthProjectContext";
import { apiFetch, getApiBase, getStoredToken } from "@/lib/api";

export default function ReportsPage() {
  const { user, activeProject, loading } = useAuthProject();
  const [history, setHistory] = useState<any[]>([]);
  const [downloading, setDownloading] = useState<string | null>(null);

  const loadHistory = async () => {
    if (!activeProject) return;
    const rows = await apiFetch<any[]>(`/reports/${activeProject.id}/history`);
    setHistory(rows);
  };

  useEffect(() => {
    loadHistory().catch(() => {});
  }, [activeProject]);

  if (!loading && !user) {
    return (
      <AppShell title="Reports & Exports">
        <AuthRequiredState moduleName="Reports & Exports" />
      </AppShell>
    );
  }

  const downloadReport = async (fmt: "pdf" | "xlsx" | "csv") => {
    if (!activeProject) return;
    setDownloading(fmt);
    try {
      const token = getStoredToken();
      const res = await fetch(
        `${getApiBase()}/reports/${activeProject.id}/export/${fmt}`,
        { headers: token ? { Authorization: `Bearer ${token}` } : {} }
      );
      if (!res.ok) throw new Error("Export failed");
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `BuildWise_${activeProject.project_name.replace(/\s+/g, "_")}.${fmt}`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
      await loadHistory();
    } finally {
      setDownloading(null);
    }
  };

  return (
    <AppShell
      title="Project Reports & Data Exports"
      subtitle="Generate comprehensive PDF, Excel (.xlsx), and CSV dossiers with sources and timestamps"
    >
      <div className="space-y-6">
        <DisclaimerBanner text="Generated reports compile your project overview, location notes, conceptual designs, Vastu & Panchanga, cost breakdown, financial analysis, and schedule with clear data timestamps and disclaimers." />

        <div className="grid gap-5 sm:grid-cols-3">
          <Card className="p-6 space-y-3">
            <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-rose-50 text-rose-600">
              <FileText className="h-6 w-6" />
            </div>
            <h3 className="text-base font-bold text-slate-900">Executive PDF Report</h3>
            <p className="text-xs text-slate-600">
              Multi-section architectural, cost, Vastu, Panchanga, financial & schedule report formatted for family & bank discussions.
            </p>
            <button
              onClick={() => downloadReport("pdf")}
              disabled={!activeProject || downloading === "pdf"}
              className="inline-flex w-full items-center justify-center gap-2 rounded-xl bg-navy-900 py-2.5 text-xs font-bold text-white hover:bg-navy-800"
            >
              <Download className="h-4 w-4" />
              {downloading === "pdf" ? "Generating PDF..." : "Download PDF Report"}
            </button>
          </Card>

          <Card className="p-6 space-y-3">
            <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-emerald-50 text-emerald-600">
              <FileSpreadsheet className="h-6 w-6" />
            </div>
            <h3 className="text-base font-bold text-slate-900">Multi-Sheet Excel (.xlsx)</h3>
            <p className="text-xs text-slate-600">
              Separate sheets for Project Overview, 20-Head Cost Breakdown & Material Quantities, 25-Stage Schedule, and Expenses.
            </p>
            <button
              onClick={() => downloadReport("xlsx")}
              disabled={!activeProject || downloading === "xlsx"}
              className="inline-flex w-full items-center justify-center gap-2 rounded-xl bg-emerald-500 py-2.5 text-xs font-bold text-navy-950 hover:bg-emerald-400"
            >
              <Download className="h-4 w-4" />
              {downloading === "xlsx" ? "Building Workbook..." : "Download Excel (.xlsx)"}
            </button>
          </Card>

          <Card className="p-6 space-y-3">
            <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-sky-50 text-sky-600">
              <Table className="h-6 w-6" />
            </div>
            <h3 className="text-base font-bold text-slate-900">Structured CSV Export</h3>
            <p className="text-xs text-slate-600">
              Clean tabular export of cost heads, schedule milestones, and recorded expenses for spreadsheet or ERP import.
            </p>
            <button
              onClick={() => downloadReport("csv")}
              disabled={!activeProject || downloading === "csv"}
              className="inline-flex w-full items-center justify-center gap-2 rounded-xl border border-slate-300 py-2.5 text-xs font-bold text-slate-800 hover:bg-slate-50"
            >
              <Download className="h-4 w-4" />
              {downloading === "csv" ? "Exporting CSV..." : "Download CSV"}
            </button>
          </Card>
        </div>

        <Card className="p-6">
          <h3 className="text-sm font-bold text-slate-900">Report Export History</h3>
          <div className="mt-3 space-y-2 text-xs">
            {history.length === 0 ? (
              <p className="text-slate-500">No reports exported yet for this project.</p>
            ) : (
              history.map((h) => (
                <div key={h.id} className="flex items-center justify-between rounded-xl border border-slate-100 bg-slate-50 px-4 py-2.5">
                  <div>
                    <div className="font-bold text-slate-900">{h.file_name}</div>
                    <div className="text-[11px] text-slate-500">Sections: {(h.sections_included || []).join(", ")}</div>
                  </div>
                  <div className="flex items-center gap-2">
                    <Badge tone="blue">{h.report_format.toUpperCase()}</Badge>
                    <span className="text-[11px] text-slate-400">{h.created_at.slice(0, 16).replace("T", " ")}</span>
                  </div>
                </div>
              ))
            )}
          </div>
        </Card>
      </div>
    </AppShell>
  );
}
