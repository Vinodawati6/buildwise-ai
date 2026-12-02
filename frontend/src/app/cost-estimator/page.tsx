"use client";

import React, { useEffect, useState } from "react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";
import { Calculator, PlusCircle } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { AuthRequiredState, Badge, Card, DisclaimerBanner } from "@/components/ui";
import { useAuthProject } from "@/context/AuthProjectContext";
import { apiFetch, formatCompactINR, formatINR } from "@/lib/api";

export default function CostEstimatorPage() {
  const { user, activeProject, loading } = useAuthProject();
  const [cities, setCities] = useState<any[]>([]);
  const [materials, setMaterials] = useState<any[]>([]);
  const [estimate, setEstimate] = useState<any>(null);
  const [busy, setBusy] = useState(false);

  const [form, setForm] = useState({
    city: "Bengaluru",
    district: "Bengaluru Urban",
    locality: "Standard Residential Zone",
    plot_size_sqft: 1200,
    built_up_area_sqft: 1800,
    floors: 2,
    construction_quality: "Standard",
    material_quality: "Standard",
    architectural_complexity: "Moderate",
    labour_requirement: "Standard Crew",
    finishing_standard: "Standard",
    include_land_cost: false,
    land_cost_inr: 0,
  });

  const [customMat, setCustomMat] = useState({
    material_name: "OPC/PPC Cement (50 kg bag)",
    unit: "bag",
    unit_price_inr: 410,
  });

  useEffect(() => {
    apiFetch<any[]>("/cost/cities").then(setCities).catch(() => {});
  }, []);

  useEffect(() => {
    apiFetch<any[]>(`/cost/materials?city=${encodeURIComponent(form.city)}`)
      .then(setMaterials)
      .catch(() => {});
  }, [form.city]);

  useEffect(() => {
    if (!activeProject) return;
    setForm((prev) => ({
      ...prev,
      city: activeProject.city || "Bengaluru",
      district: activeProject.district || "Bengaluru Urban",
      plot_size_sqft: activeProject.land_property?.total_area_sqft || 1200,
      built_up_area_sqft: activeProject.building_requirement?.built_up_area_sqft || 1800,
      floors: activeProject.floors || 2,
    }));
    apiFetch<any[]>(`/cost/project/${activeProject.id}`)
      .then((rows) => {
        if (rows.length > 0) setEstimate(rows[0]);
      })
      .catch(() => {});
  }, [activeProject]);

  if (!loading && !user) {
    return (
      <AppShell title="Construction Cost Calculator">
        <AuthRequiredState moduleName="Construction Cost Engine" />
      </AppShell>
    );
  }

  const runEstimate = async () => {
    if (!activeProject) return;
    setBusy(true);
    try {
      const res = await apiFetch("/cost/estimate", {
        method: "POST",
        body: JSON.stringify({ project_id: activeProject.id, ...form }),
      });
      setEstimate(res);
    } finally {
      setBusy(false);
    }
  };

  const saveCustomRate = async () => {
    await apiFetch("/cost/materials/custom", {
      method: "POST",
      body: JSON.stringify({ city: form.city, ...customMat }),
    });
    const refreshed = await apiFetch<any[]>(`/cost/materials?city=${encodeURIComponent(form.city)}`);
    setMaterials(refreshed);
  };

  const stageChart = (estimate?.stage_expenses || []).map((s: any) => ({
    stage: s.stage.split(".")[1]?.trim().slice(0, 16) || s.stage,
    lakh: Number((s.amount_inr / 100000).toFixed(2)),
  }));

  return (
    <AppShell
      title="Live Construction Cost Estimation Engine"
      subtitle="Indian city-indexed 20-head BOQ breakdown, material quantities & Low / Standard / Premium scenarios"
    >
      <div className="space-y-6">
        <DisclaimerBanner text="Indicative Schedule Benchmark: Material rates reference Karnataka/State PWD & market baselines (ref date 2026-12-01). No live supplier feed is fabricated; update custom quotes below or obtain 3 local contractor BOQs before awarding." />

        <div className="grid gap-6 lg:grid-cols-12">
          <Card className="p-5 lg:col-span-4 space-y-4">
            <h2 className="flex items-center gap-2 text-sm font-bold text-slate-900">
              <Calculator className="h-4 w-4 text-emerald-600" />
              Project & Specification Inputs
            </h2>
            <div className="grid grid-cols-2 gap-3 text-xs">
              <div className="col-span-2">
                <label className="font-semibold text-slate-700">City</label>
                <select
                  value={form.city}
                  onChange={(e) => {
                    const match = cities.find((c) => c.city === e.target.value);
                    setForm({ ...form, city: e.target.value, district: match?.district || form.district });
                  }}
                  className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2"
                >
                  {cities.map((c) => (
                    <option key={c.city} value={c.city}>
                      {c.city} ({c.state}) — Base ₹{c.base_rate_sqft}/sqft
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="font-semibold text-slate-700">Plot (sqft)</label>
                <input type="number" value={form.plot_size_sqft} onChange={(e) => setForm({ ...form, plot_size_sqft: Number(e.target.value) })} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2" />
              </div>
              <div>
                <label className="font-semibold text-slate-700">Built-Up Area (sqft)</label>
                <input type="number" value={form.built_up_area_sqft} onChange={(e) => setForm({ ...form, built_up_area_sqft: Number(e.target.value) })} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2" />
              </div>
              <div>
                <label className="font-semibold text-slate-700">Floors</label>
                <input type="number" min={1} max={20} value={form.floors} onChange={(e) => setForm({ ...form, floors: Number(e.target.value) })} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2" />
              </div>
              <div>
                <label className="font-semibold text-slate-700">Quality Grade</label>
                <select value={form.construction_quality} onChange={(e) => setForm({ ...form, construction_quality: e.target.value })} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2">
                  <option>Economy</option><option>Standard</option><option>Premium</option><option>Luxury</option>
                </select>
              </div>
              <div>
                <label className="font-semibold text-slate-700">Material Tier</label>
                <select value={form.material_quality} onChange={(e) => setForm({ ...form, material_quality: e.target.value })} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2">
                  <option>Economy</option><option>Standard</option><option>Premium</option>
                </select>
              </div>
              <div>
                <label className="font-semibold text-slate-700">Finishing</label>
                <select value={form.finishing_standard} onChange={(e) => setForm({ ...form, finishing_standard: e.target.value })} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2">
                  <option>Economy</option><option>Standard</option><option>Premium</option>
                </select>
              </div>
              <div className="col-span-2">
                <label className="flex items-center gap-2 font-semibold text-slate-700">
                  <input type="checkbox" checked={form.include_land_cost} onChange={(e) => setForm({ ...form, include_land_cost: e.target.checked })} />
                  Include Land Purchase Cost (INR)
                </label>
                {form.include_land_cost && (
                  <input type="number" value={form.land_cost_inr} onChange={(e) => setForm({ ...form, land_cost_inr: Number(e.target.value) })} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2" />
                )}
              </div>
            </div>
            <button
              onClick={runEstimate}
              disabled={busy || !activeProject}
              className="w-full rounded-xl bg-navy-900 py-3 text-xs font-bold text-white hover:bg-navy-800 transition"
            >
              {busy ? "Calculating BOQ..." : "Calculate Detailed Estimate"}
            </button>

            {/* Custom Verified Supplier Quote Override */}
            <div className="border-t border-slate-200 pt-4 space-y-2 text-xs">
              <div className="font-bold text-slate-800">Add Verified Local Supplier Quote</div>
              <select
                value={customMat.material_name}
                onChange={(e) => {
                  const m = materials.find((x) => x.material_name === e.target.value);
                  setCustomMat({ ...customMat, material_name: e.target.value, unit: m?.unit || "unit" });
                }}
                className="w-full rounded-xl border border-slate-300 px-2.5 py-2"
              >
                {materials.map((m) => (
                  <option key={m.material_name} value={m.material_name}>{m.material_name} ({m.unit})</option>
                ))}
              </select>
              <div className="flex gap-2">
                <input type="number" value={customMat.unit_price_inr} onChange={(e) => setCustomMat({ ...customMat, unit_price_inr: Number(e.target.value) })} className="flex-1 rounded-xl border border-slate-300 px-2.5 py-2" />
                <button onClick={saveCustomRate} className="inline-flex items-center gap-1 rounded-xl bg-emerald-500 px-3 py-2 font-bold text-navy-950">
                  <PlusCircle className="h-3.5 w-3.5" /> Save Quote
                </button>
              </div>
            </div>
          </Card>

          {/* Estimate Results */}
          <div className="lg:col-span-8 space-y-5">
            {!estimate ? (
              <Card className="p-12 text-center text-sm text-slate-500">
                Configure your city, built-up area, and quality specifications and click <strong>Calculate Detailed Estimate</strong>.
              </Card>
            ) : (
              <>
                <div className="grid gap-4 sm:grid-cols-3">
                  <Card className="p-4 border-l-4 border-l-sky-500">
                    <div className="text-xs text-slate-500">Minimum (Economy)</div>
                    <div className="mt-1 text-xl font-extrabold text-slate-900">{formatCompactINR(estimate.minimum_budget)}</div>
                    <div className="text-[11px] text-slate-500">{formatINR(estimate.scenarios?.low?.cost_per_sqft)} / sqft</div>
                  </Card>
                  <Card className="p-4 border-l-4 border-l-emerald-500 bg-emerald-50/30">
                    <div className="text-xs font-semibold text-emerald-700">Selected Specification</div>
                    <div className="mt-1 text-xl font-extrabold text-navy-900">{formatCompactINR(estimate.total_construction_cost)}</div>
                    <div className="text-[11px] text-emerald-700">{formatINR(estimate.cost_per_sqft)} / sqft • +8% Contingency</div>
                  </Card>
                  <Card className="p-4 border-l-4 border-l-indigo-500">
                    <div className="text-xs text-slate-500">Premium / Luxury</div>
                    <div className="mt-1 text-xl font-extrabold text-slate-900">{formatCompactINR(estimate.premium_budget)}</div>
                    <div className="text-[11px] text-slate-500">{formatINR(estimate.scenarios?.high?.cost_per_sqft)} / sqft</div>
                  </Card>
                </div>

                <Card className="p-5">
                  <div className="flex items-center justify-between">
                    <h3 className="text-sm font-bold text-slate-900">Stage-Wise Cashflow (₹ Lakh)</h3>
                    <Badge tone="slate">Ref: {estimate.price_reference_date}</Badge>
                  </div>
                  <p className="mt-1 text-[11px] text-slate-500">{estimate.data_source_note}</p>
                  <div className="mt-3 h-52">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={stageChart}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                        <XAxis dataKey="stage" tick={{ fontSize: 10 }} />
                        <YAxis tick={{ fontSize: 10 }} />
                        <Tooltip />
                        <Bar dataKey="lakh" fill="#0f172a" radius={[5, 5, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </Card>

                {/* Material Quantities */}
                <Card className="p-5">
                  <h3 className="text-sm font-bold text-slate-900">Estimated Core Material Quantities</h3>
                  <div className="mt-3 overflow-x-auto">
                    <table className="w-full text-left text-xs">
                      <thead>
                        <tr className="border-b border-slate-200 text-slate-500">
                          <th className="py-2 pr-3">Material</th>
                          <th className="py-2 pr-3">Quantity</th>
                          <th className="py-2 pr-3">Rate</th>
                          <th className="py-2 pr-3">Estimated Cost</th>
                          <th className="py-2">Basis</th>
                        </tr>
                      </thead>
                      <tbody>
                        {(estimate.material_quantities || []).map((m: any) => (
                          <tr key={m.material_name} className="border-b border-slate-100">
                            <td className="py-2 pr-3 font-semibold text-slate-900">{m.material_name}</td>
                            <td className="py-2 pr-3">{m.quantity} {m.unit}</td>
                            <td className="py-2 pr-3">{formatINR(m.unit_rate_inr)}</td>
                            <td className="py-2 pr-3 font-semibold">{formatINR(m.total_cost_inr)}</td>
                            <td className="py-2 text-slate-500">{m.notes}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </Card>

                {/* 20-Head Breakdown A..T */}
                <Card className="p-5">
                  <h3 className="text-sm font-bold text-slate-900">Complete 20-Head Cost Breakdown (A–T)</h3>
                  <div className="mt-3 grid gap-2 sm:grid-cols-2 text-xs">
                    {(estimate.line_items || []).map((item: any) => (
                      <div key={item.code} className="flex items-center justify-between rounded-xl border border-slate-100 bg-slate-50 px-3 py-2">
                        <div>
                          <span className="font-bold text-navy-900">{item.code}.</span> {item.head}
                        </div>
                        <span className="font-bold text-slate-900">{formatINR(item.amount_inr)}</span>
                      </div>
                    ))}
                  </div>
                </Card>
              </>
            )}
          </div>
        </div>
      </div>
    </AppShell>
  );
}
