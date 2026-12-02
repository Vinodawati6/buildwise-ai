"use client";

import React, { useEffect, useState } from "react";
import { ShieldCheck, Wallet } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { AuthRequiredState, Badge, Card, DisclaimerBanner } from "@/components/ui";
import { useAuthProject } from "@/context/AuthProjectContext";
import { apiFetch, formatCompactINR, formatINR } from "@/lib/api";

export default function FinancialPlannerPage() {
  const { user, activeProject, loading } = useAuthProject();
  const [result, setResult] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  const [form, setForm] = useState({
    total_savings: 1500000,
    current_available_cash: 400000,
    monthly_income: 145000,
    monthly_expenses: 50000,
    existing_loans_emi: 12000,
    expected_land_cost: 0,
    construction_budget: 3870000,
    expected_future_monthly_savings: 45000,
    months_until_completion: 12,
    loan_interest_rate: 8.75,
    loan_tenure_years: 20,
  });

  useEffect(() => {
    if (!activeProject) return;
    setForm((prev) => ({
      ...prev,
      total_savings: activeProject.current_savings || 1500000,
      monthly_income: activeProject.monthly_income || 145000,
      existing_loans_emi: activeProject.existing_loans || 0,
      construction_budget: activeProject.available_budget || 3870000,
      expected_future_monthly_savings: activeProject.monthly_savings_capacity || 45000,
    }));
    apiFetch<any[]>(`/finance/project/${activeProject.id}`)
      .then((rows) => {
        if (rows.length > 0) setResult(rows[0]);
      })
      .catch(() => {});
  }, [activeProject]);

  if (!loading && !user) {
    return (
      <AppShell title="Financial Intelligence & Budget Analyzer">
        <AuthRequiredState moduleName="Financial Planner" />
      </AppShell>
    );
  }

  const runAnalysis = async () => {
    if (!activeProject) return;
    setBusy(true);
    try {
      const res = await apiFetch("/finance/analyze", {
        method: "POST",
        body: JSON.stringify({ project_id: activeProject.id, ...form }),
      });
      setResult(res);
    } finally {
      setBusy(false);
    }
  };

  return (
    <AppShell
      title="Financial Intelligence & Budget Analyzer"
      subtitle="Affordability scoring, emergency reserves, EMI comparisons & Budget/Balanced/Premium plans"
    >
      <div className="space-y-6">
        <DisclaimerBanner text="BuildWise AI provides financial planning calculations only and never guarantees bank loan sanction, interest rates, or future real-estate appreciation." />

        <div className="grid gap-6 lg:grid-cols-12">
          <Card className="p-5 lg:col-span-4 space-y-3 text-xs">
            <h2 className="flex items-center gap-2 text-sm font-bold text-slate-900">
              <Wallet className="h-4 w-4 text-emerald-600" />
              Household & Project Financial Inputs
            </h2>
            {[
              ["total_savings", "Total Savings (INR)"],
              ["current_available_cash", "Liquid Cash Available (INR)"],
              ["monthly_income", "Monthly Household Income (INR)"],
              ["monthly_expenses", "Monthly Living Expenses (INR)"],
              ["existing_loans_emi", "Existing Loan EMIs (INR/mo)"],
              ["expected_land_cost", "Expected Land Cost (INR)"],
              ["construction_budget", "Construction Budget (INR)"],
              ["expected_future_monthly_savings", "Future Monthly Savings (INR)"],
              ["months_until_completion", "Build Duration (Months)"],
              ["loan_interest_rate", "Home Loan Interest (% p.a.)"],
              ["loan_tenure_years", "Loan Tenure (Years)"],
            ].map(([k, label]) => (
              <div key={k}>
                <label className="font-semibold text-slate-700">{label}</label>
                <input
                  type="number"
                  step={k === "loan_interest_rate" ? "0.05" : "1"}
                  value={(form as any)[k]}
                  onChange={(e) => setForm({ ...form, [k]: Number(e.target.value) })}
                  className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-1.5"
                />
              </div>
            ))}
            <button
              onClick={runAnalysis}
              disabled={busy || !activeProject}
              className="w-full rounded-xl bg-navy-900 py-3 font-bold text-white hover:bg-navy-800 transition"
            >
              {busy ? "Analyzing Affordability..." : "Analyze Financial Feasibility"}
            </button>
          </Card>

          <div className="lg:col-span-8 space-y-5">
            {!result ? (
              <Card className="p-12 text-center text-sm text-slate-500">
                Enter your savings, income, and project budget on the left and click <strong>Analyze Financial Feasibility</strong>.
              </Card>
            ) : (
              <>
                <div className="grid gap-4 sm:grid-cols-4">
                  <Card className="p-4">
                    <div className="text-xs text-slate-500">Affordability Score</div>
                    <div className="mt-1 text-2xl font-extrabold text-emerald-600">{result.affordability_score}/100</div>
                    <div className="text-[11px] text-slate-600">{result.risk_assessment}</div>
                  </Card>
                  <Card className="p-4">
                    <div className="text-xs text-slate-500">Usable Own Funds</div>
                    <div className="mt-1 text-xl font-extrabold text-navy-900">{formatCompactINR(result.available_resources)}</div>
                    <div className="text-[11px] text-slate-500">Reserve kept: {formatCompactINR(result.recommended_emergency_reserve)}</div>
                  </Card>
                  <Card className="p-4">
                    <div className="text-xs text-slate-500">Est. Loan Required</div>
                    <div className="mt-1 text-xl font-extrabold text-sky-700">{formatCompactINR(result.estimated_loan_required)}</div>
                    <div className="text-[11px] text-slate-500">Gap: {formatCompactINR(result.funding_gap)}</div>
                  </Card>
                  <Card className="p-4">
                    <div className="text-xs text-slate-500">Estimated Monthly EMI</div>
                    <div className="mt-1 text-xl font-extrabold text-slate-900">{formatINR(result.monthly_emi)}</div>
                    <div className="text-[11px] text-slate-500">Target Save: {formatINR(result.monthly_savings_target)}/mo</div>
                  </Card>
                </div>

                {/* 3 Plans */}
                <div className="grid gap-4 sm:grid-cols-3">
                  {(result.plans || []).map((p: any) => (
                    <Card key={p.name} className="p-4 space-y-2 text-xs">
                      <Badge tone={p.name.includes("Balanced") ? "emerald" : "blue"}>{p.name}</Badge>
                      <div className="text-lg font-extrabold text-slate-900">{formatCompactINR(p.target_cost_inr)}</div>
                      <div className="text-slate-600">Loan: {formatCompactINR(p.loan_needed_inr)} • EMI: {formatINR(p.estimated_emi_inr)}/mo</div>
                      <p className="text-[11px] text-slate-500">{p.highlights}</p>
                    </Card>
                  ))}
                </div>

                {/* Loan Repayment Comparison */}
                <Card className="p-5">
                  <h3 className="text-sm font-bold text-slate-900">Loan Tenure & Repayment Comparison</h3>
                  <div className="mt-3 overflow-x-auto">
                    <table className="w-full text-left text-xs">
                      <thead>
                        <tr className="border-b border-slate-200 text-slate-500">
                          <th className="py-2 pr-3">Tenure</th>
                          <th className="py-2 pr-3">Monthly EMI</th>
                          <th className="py-2 pr-3">Total Interest</th>
                          <th className="py-2">Total Repayment</th>
                        </tr>
                      </thead>
                      <tbody>
                        {(result.loan_comparison || []).map((lc: any) => (
                          <tr key={lc.tenure_years} className="border-b border-slate-100">
                            <td className="py-2 pr-3 font-semibold">{lc.tenure_years} Years</td>
                            <td className="py-2 pr-3 font-bold text-navy-900">{formatINR(lc.monthly_emi_inr)}</td>
                            <td className="py-2 pr-3 text-amber-700">{formatCompactINR(lc.total_interest_inr)}</td>
                            <td className="py-2">{formatCompactINR(lc.total_repayment_inr)}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </Card>

                {/* Shortfall & Optimization Strategies */}
                <Card className="p-5 space-y-2 text-xs">
                  <h3 className="flex items-center gap-2 text-sm font-bold text-slate-900">
                    <ShieldCheck className="h-4 w-4 text-emerald-600" />
                    Actionable Financial & Phasing Recommendations
                  </h3>
                  {(result.shortfall_recommendations || []).map((rec: string, i: number) => (
                    <div key={i} className="rounded-lg bg-slate-50 px-3 py-2 text-slate-700">• {rec}</div>
                  ))}
                </Card>
              </>
            )}
          </div>
        </div>
      </div>
    </AppShell>
  );
}
