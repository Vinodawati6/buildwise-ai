"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
} from "recharts";
import {
  ArrowRight,
  Calculator,
  CalendarClock,
  FolderPlus,
  PencilRuler,
  Sun,
  Wallet,
} from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { AuthRequiredState, Badge, Card, DisclaimerBanner } from "@/components/ui";
import { useAuthProject } from "@/context/AuthProjectContext";
import { apiFetch, formatCompactINR, formatINR } from "@/lib/api";

export default function DashboardPage() {
  const { user, projects, activeProject, loading, setActiveProjectId } =
    useAuthProject();
  const [dash, setDash] = useState<any>(null);

  useEffect(() => {
    if (!activeProject) return;
    apiFetch(`/projects/${activeProject.id}/dashboard`)
      .then(setDash)
      .catch(() => setDash(null));
  }, [activeProject]);

  if (!loading && !user) {
    return (
      <AppShell title="User Dashboard" subtitle="Project Command Center">
        <AuthRequiredState moduleName="Dashboard" />
      </AppShell>
    );
  }

  const kpis = dash?.kpis;
  const stageChart = (dash?.latest_cost_stages || []).map((s: any) => ({
    name: s.stage.split(".")[1]?.trim().slice(0, 14) || s.stage,
    amountLakh: Number((s.amount_inr / 100000).toFixed(2)),
  }));

  return (
    <AppShell
      title="User Dashboard"
      subtitle="Overview of your construction plans, budget health, designs, and execution timeline"
    >
      <div className="space-y-6">
        <DisclaimerBanner text="All design concepts, cost breakdowns, and affordability projections shown here are planning estimates. Obtain licensed structural, soil, and municipal approvals prior to construction." />

        {!activeProject ? (
          <Card className="p-10 text-center">
            <h2 className="text-xl font-bold text-slate-900">
              Create Your First Construction Project
            </h2>
            <p className="mt-2 text-sm text-slate-600">
              Launch the Smart Onboarding Wizard to capture plot dimensions, family requirements, and budget.
            </p>
            <Link
              href="/projects/new"
              className="mt-5 inline-flex items-center gap-2 rounded-xl bg-emerald-500 px-5 py-2.5 text-sm font-bold text-navy-950"
            >
              <FolderPlus className="h-4 w-4" />
              Create Project
            </Link>
          </Card>
        ) : (
          <>
            {/* KPI Row */}
            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
              <Card className="p-5">
                <div className="text-xs font-medium text-slate-500">
                  Target Budget
                </div>
                <div className="mt-1 text-2xl font-extrabold text-navy-900">
                  {formatCompactINR(activeProject.available_budget)}
                </div>
                <div className="mt-1 text-xs text-slate-500">
                  Savings: {formatCompactINR(activeProject.current_savings)}
                </div>
              </Card>
              <Card className="p-5">
                <div className="text-xs font-medium text-slate-500">
                  Estimated Build Cost
                </div>
                <div className="mt-1 text-2xl font-extrabold text-emerald-600">
                  {kpis?.estimated_cost_inr
                    ? formatCompactINR(kpis.estimated_cost_inr)
                    : "Run Cost Engine"}
                </div>
                <div className="mt-1 text-xs text-slate-500">
                  {kpis?.cost_per_sqft_inr
                    ? `${formatINR(kpis.cost_per_sqft_inr)} / sq ft`
                    : `${activeProject.city} benchmark ready`}
                </div>
              </Card>
              <Card className="p-5">
                <div className="text-xs font-medium text-slate-500">
                  Affordability & Vastu
                </div>
                <div className="mt-1 flex items-baseline gap-3">
                  <span className="text-2xl font-extrabold text-sky-600">
                    {kpis?.affordability_score ? `${kpis.affordability_score}/100` : "—"}
                  </span>
                  <span className="text-sm font-semibold text-amber-600">
                    Vastu: {kpis?.vastu_score ? `${kpis.vastu_score}%` : "—"}
                  </span>
                </div>
                <div className="mt-1 text-xs text-slate-500">
                  {kpis?.designs_saved || 0} saved architectural concepts
                </div>
              </Card>
              <Card className="p-5">
                <div className="text-xs font-medium text-slate-500">
                  Schedule Progress
                </div>
                <div className="mt-1 text-2xl font-extrabold text-navy-900">
                  {kpis?.overall_progress_pct ?? activeProject.progress_pct}%
                </div>
                <div className="mt-1 text-xs text-slate-500">
                  {kpis?.tasks_completed || 0}/{kpis?.tasks_total || 25} stages completed
                </div>
              </Card>
            </div>

            {/* Quick Action Strip */}
            <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
              <Link
                href="/design-studio"
                className="flex items-center justify-between rounded-2xl border border-slate-200 bg-white p-4 hover:border-emerald-400 transition"
              >
                <div className="flex items-center gap-3">
                  <PencilRuler className="h-5 w-5 text-sky-600" />
                  <span className="text-sm font-semibold">AI Design Studio</span>
                </div>
                <ArrowRight className="h-4 w-4 text-slate-400" />
              </Link>
              <Link
                href="/cost-estimator"
                className="flex items-center justify-between rounded-2xl border border-slate-200 bg-white p-4 hover:border-emerald-400 transition"
              >
                <div className="flex items-center gap-3">
                  <Calculator className="h-5 w-5 text-emerald-600" />
                  <span className="text-sm font-semibold">Cost Calculator</span>
                </div>
                <ArrowRight className="h-4 w-4 text-slate-400" />
              </Link>
              <Link
                href="/vastu-panchanga"
                className="flex items-center justify-between rounded-2xl border border-slate-200 bg-white p-4 hover:border-emerald-400 transition"
              >
                <div className="flex items-center gap-3">
                  <Sun className="h-5 w-5 text-amber-500" />
                  <span className="text-sm font-semibold">Vastu & Panchanga</span>
                </div>
                <ArrowRight className="h-4 w-4 text-slate-400" />
              </Link>
              <Link
                href="/financial-planner"
                className="flex items-center justify-between rounded-2xl border border-slate-200 bg-white p-4 hover:border-emerald-400 transition"
              >
                <div className="flex items-center gap-3">
                  <Wallet className="h-5 w-5 text-indigo-600" />
                  <span className="text-sm font-semibold">Financial Analyzer</span>
                </div>
                <ArrowRight className="h-4 w-4 text-slate-400" />
              </Link>
            </div>

            {/* Chart & Schedule Preview */}
            <div className="grid gap-6 lg:grid-cols-12">
              <Card className="p-6 lg:col-span-7">
                <div className="flex items-center justify-between">
                  <div>
                    <h3 className="text-base font-bold text-slate-900">
                      Stage-Wise Cost Projection (₹ Lakh)
                    </h3>
                    <p className="text-xs text-slate-500">
                      Run Cost Estimator to refresh stage cashflow based on your latest specifications
                    </p>
                  </div>
                  <Link
                    href="/cost-estimator"
                    className="text-xs font-semibold text-sky-600 hover:underline"
                  >
                    Recalculate →
                  </Link>
                </div>
                <div className="mt-4 h-64">
                  {stageChart.length > 0 ? (
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={stageChart}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                        <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                        <YAxis tick={{ fontSize: 11 }} />
                        <Tooltip />
                        <Bar
                          dataKey="amountLakh"
                          fill="#10b981"
                          radius={[6, 6, 0, 0]}
                        />
                      </BarChart>
                    </ResponsiveContainer>
                  ) : (
                    <div className="flex h-full flex-col items-center justify-center rounded-xl border border-dashed border-slate-200 bg-slate-50 text-center">
                      <p className="text-sm font-medium text-slate-600">
                        No cost estimate saved for this project yet.
                      </p>
                      <Link
                        href="/cost-estimator"
                        className="mt-3 rounded-xl bg-navy-900 px-4 py-2 text-xs font-semibold text-white"
                      >
                        Calculate Construction Cost
                      </Link>
                    </div>
                  )}
                </div>
              </Card>

              <Card className="p-6 lg:col-span-5">
                <div className="flex items-center justify-between">
                  <h3 className="flex items-center gap-2 text-base font-bold text-slate-900">
                    <CalendarClock className="h-4 w-4 text-emerald-600" />
                    Upcoming Construction Stages
                  </h3>
                  <Link
                    href="/project-manager"
                    className="text-xs font-semibold text-sky-600 hover:underline"
                  >
                    Full 25-Stage Gantt →
                  </Link>
                </div>
                <div className="mt-4 space-y-3">
                  {(dash?.upcoming_tasks || []).map((t: any) => (
                    <div
                      key={t.stage_number}
                      className="flex items-center justify-between rounded-xl border border-slate-100 bg-slate-50 px-3.5 py-2.5"
                    >
                      <div className="min-w-0">
                        <div className="truncate text-xs font-semibold text-slate-900">
                          {t.stage_number}. {t.title}
                        </div>
                        <div className="text-[11px] text-slate-500">
                          {t.start_date} → {t.end_date}
                        </div>
                      </div>
                      <Badge
                        tone={
                          t.status === "completed"
                            ? "emerald"
                            : t.status === "in_progress"
                            ? "blue"
                            : "slate"
                        }
                      >
                        {t.progress_pct}%
                      </Badge>
                    </div>
                  ))}
                </div>
              </Card>
            </div>

            {/* Saved Projects Table */}
            <Card className="p-6">
              <div className="flex items-center justify-between">
                <h3 className="text-base font-bold text-slate-900">
                  Saved Projects ({projects.length})
                </h3>
                <Link
                  href="/projects/new"
                  className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-500 px-3.5 py-2 text-xs font-bold text-navy-950"
                >
                  <FolderPlus className="h-3.5 w-3.5" />
                  New Project
                </Link>
              </div>
              <div className="mt-4 overflow-x-auto">
                <table className="w-full text-left text-xs">
                  <thead>
                    <tr className="border-b border-slate-200 text-slate-500">
                      <th className="py-2.5 pr-4">Project</th>
                      <th className="py-2.5 pr-4">Type</th>
                      <th className="py-2.5 pr-4">Location</th>
                      <th className="py-2.5 pr-4">Plot</th>
                      <th className="py-2.5 pr-4">Budget</th>
                      <th className="py-2.5 pr-4">Progress</th>
                      <th className="py-2.5">Action</th>
                    </tr>
                  </thead>
                  <tbody>
                    {projects.map((p) => (
                      <tr
                        key={p.id}
                        className={`border-b border-slate-100 ${
                          p.id === activeProject.id ? "bg-emerald-50/40" : ""
                        }`}
                      >
                        <td className="py-3 pr-4 font-semibold text-slate-900">
                          {p.project_name}
                        </td>
                        <td className="py-3 pr-4">{p.project_type}</td>
                        <td className="py-3 pr-4">
                          {p.city}, {p.state}
                        </td>
                        <td className="py-3 pr-4">
                          {p.land_property
                            ? `${p.land_property.width_ft}' x ${p.land_property.length_ft}'`
                            : "—"}
                        </td>
                        <td className="py-3 pr-4">
                          {formatCompactINR(p.available_budget)}
                        </td>
                        <td className="py-3 pr-4">{p.progress_pct}%</td>
                        <td className="py-3">
                          <button
                            onClick={() => setActiveProjectId(p.id)}
                            className={`rounded-lg px-3 py-1 font-semibold ${
                              p.id === activeProject.id
                                ? "bg-emerald-600 text-white"
                                : "border border-slate-300 text-slate-700 hover:bg-slate-100"
                            }`}
                          >
                            {p.id === activeProject.id ? "Active" : "Select"}
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Card>
          </>
        )}
      </div>
    </AppShell>
  );
}
