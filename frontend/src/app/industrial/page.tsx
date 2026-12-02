"use client";

import React, { useEffect, useState } from "react";
import { AlertOctagon, Factory } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { AuthRequiredState, Badge, Card, DisclaimerBanner } from "@/components/ui";
import { useAuthProject } from "@/context/AuthProjectContext";
import { apiFetch, formatCompactINR } from "@/lib/api";

export default function IndustrialPlannerPage() {
  const { user, activeProject, loading } = useAuthProject();
  const [plan, setPlan] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  const [form, setForm] = useState({
    facility_type: "Manufacturing Factory",
    industry_type: "Precision Engineering",
    land_width_ft: 100,
    land_length_ft: 150,
    production_capacity: "2 Shifts / Medium Batch",
    employee_count: 45,
    machinery_area_sqft: 4500,
    storage_area_sqft: 2500,
    loading_bays: 2,
    power_requirement_kva: 150,
    water_requirement_kld: 12,
    ventilation_ach: 8,
    fire_safety_level: "Hydrant + Automatic Sprinkler + Smoke Exhaust",
    office_area_sqft: 1200,
    truck_parking_bays: 4,
  });

  useEffect(() => {
    if (!activeProject) return;
    apiFetch<any[]>(`/industrial/project/${activeProject.id}`)
      .then((rows) => {
        if (rows.length > 0) setPlan(rows[0]);
      })
      .catch(() => {});
  }, [activeProject]);

  if (!loading && !user) {
    return (
      <AppShell title="Industrial Construction Planner">
        <AuthRequiredState moduleName="Industrial Construction Planner" />
      </AppShell>
    );
  }

  const runPlanner = async () => {
    if (!activeProject) return;
    setBusy(true);
    try {
      const res = await apiFetch("/industrial/plan", {
        method: "POST",
        body: JSON.stringify({ project_id: activeProject.id, ...form }),
      });
      setPlan(res);
    } finally {
      setBusy(false);
    }
  };

  return (
    <AppShell
      title="Industrial Construction Planner"
      subtitle="Factories, warehouses, PEB sheds & logistics facilities with utility & fire safety sizing"
    >
      <div className="space-y-6">
        <DisclaimerBanner text="Mandatory Engineering Review: Industrial layouts are preliminary zoning concepts only. Licensed Structural (PEB/RCC), CEIG Electrical, Fire Department NOC, and Pollution Board (SPCB) approvals are mandatory before construction." />

        <div className="grid gap-6 lg:grid-cols-12">
          <Card className="p-5 lg:col-span-4 space-y-3 text-xs">
            <h2 className="flex items-center gap-2 text-sm font-bold text-slate-900">
              <Factory className="h-4 w-4 text-emerald-600" />
              Industrial Facility Parameters
            </h2>
            <div>
              <label className="font-semibold text-slate-700">Facility Type</label>
              <select value={form.facility_type} onChange={(e) => setForm({ ...form, facility_type: e.target.value })} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2">
                <option>Manufacturing Factory</option>
                <option>Warehouse</option>
                <option>Workshop</option>
                <option>Industrial Shed</option>
                <option>Logistics Facility</option>
              </select>
            </div>
            <div>
              <label className="font-semibold text-slate-700">Industry Type</label>
              <input value={form.industry_type} onChange={(e) => setForm({ ...form, industry_type: e.target.value })} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2" />
            </div>
            <div className="grid grid-cols-2 gap-2">
              <div><label className="font-semibold text-slate-700">Land Width (ft)</label><input type="number" value={form.land_width_ft} onChange={(e) => setForm({ ...form, land_width_ft: Number(e.target.value) })} className="mt-1 w-full rounded-xl border border-slate-300 px-2.5 py-1.5" /></div>
              <div><label className="font-semibold text-slate-700">Land Length (ft)</label><input type="number" value={form.land_length_ft} onChange={(e) => setForm({ ...form, land_length_ft: Number(e.target.value) })} className="mt-1 w-full rounded-xl border border-slate-300 px-2.5 py-1.5" /></div>
              <div><label className="font-semibold text-slate-700">Machinery (sqft)</label><input type="number" value={form.machinery_area_sqft} onChange={(e) => setForm({ ...form, machinery_area_sqft: Number(e.target.value) })} className="mt-1 w-full rounded-xl border border-slate-300 px-2.5 py-1.5" /></div>
              <div><label className="font-semibold text-slate-700">Storage (sqft)</label><input type="number" value={form.storage_area_sqft} onChange={(e) => setForm({ ...form, storage_area_sqft: Number(e.target.value) })} className="mt-1 w-full rounded-xl border border-slate-300 px-2.5 py-1.5" /></div>
              <div><label className="font-semibold text-slate-700">Office (sqft)</label><input type="number" value={form.office_area_sqft} onChange={(e) => setForm({ ...form, office_area_sqft: Number(e.target.value) })} className="mt-1 w-full rounded-xl border border-slate-300 px-2.5 py-1.5" /></div>
              <div><label className="font-semibold text-slate-700">Employees</label><input type="number" value={form.employee_count} onChange={(e) => setForm({ ...form, employee_count: Number(e.target.value) })} className="mt-1 w-full rounded-xl border border-slate-300 px-2.5 py-1.5" /></div>
              <div><label className="font-semibold text-slate-700">Power (kVA)</label><input type="number" value={form.power_requirement_kva} onChange={(e) => setForm({ ...form, power_requirement_kva: Number(e.target.value) })} className="mt-1 w-full rounded-xl border border-slate-300 px-2.5 py-1.5" /></div>
              <div><label className="font-semibold text-slate-700">Water (KLD)</label><input type="number" value={form.water_requirement_kld} onChange={(e) => setForm({ ...form, water_requirement_kld: Number(e.target.value) })} className="mt-1 w-full rounded-xl border border-slate-300 px-2.5 py-1.5" /></div>
              <div><label className="font-semibold text-slate-700">Loading Bays</label><input type="number" value={form.loading_bays} onChange={(e) => setForm({ ...form, loading_bays: Number(e.target.value) })} className="mt-1 w-full rounded-xl border border-slate-300 px-2.5 py-1.5" /></div>
              <div><label className="font-semibold text-slate-700">Truck Bays</label><input type="number" value={form.truck_parking_bays} onChange={(e) => setForm({ ...form, truck_parking_bays: Number(e.target.value) })} className="mt-1 w-full rounded-xl border border-slate-300 px-2.5 py-1.5" /></div>
            </div>
            <button
              onClick={runPlanner}
              disabled={busy || !activeProject}
              className="w-full rounded-xl bg-navy-900 py-3 font-bold text-white hover:bg-navy-800 transition"
            >
              {busy ? "Generating Site Layout..." : "Generate Industrial Layout & Cost"}
            </button>
          </Card>

          <div className="lg:col-span-8 space-y-5">
            {!plan ? (
              <Card className="p-12 text-center text-sm text-slate-500">
                Configure industrial land, power/water load, and bays to generate a preliminary industrial zone layout.
              </Card>
            ) : (
              <>
                <div className="grid gap-4 sm:grid-cols-3">
                  <Card className="p-4">
                    <div className="text-xs text-slate-500">Estimated Build Cost</div>
                    <div className="mt-1 text-2xl font-extrabold text-emerald-600">{formatCompactINR(plan.estimated_cost_inr)}</div>
                  </Card>
                  <Card className="p-4">
                    <div className="text-xs text-slate-500">Ground Coverage</div>
                    <div className="mt-1 text-2xl font-extrabold text-navy-900">{plan.space_utilization?.ground_coverage_pct}%</div>
                    <div className="text-[11px] text-slate-500">{plan.space_utilization?.covered_built_up_sqft?.toLocaleString()} sqft covered</div>
                  </Card>
                  <Card className="p-4">
                    <div className="text-xs text-slate-500">Fire & Logistics Open Area</div>
                    <div className="mt-1 text-2xl font-extrabold text-sky-600">{plan.space_utilization?.open_logistics_and_fire_pct}%</div>
                  </Card>
                </div>

                <Card className="p-4">
                  <div
                    className="rounded-xl overflow-hidden"
                    dangerouslySetInnerHTML={{ __html: plan.svg_layout }}
                  />
                </Card>

                <Card className="p-5">
                  <h3 className="text-sm font-bold text-slate-900">Functional Zone Allocation</h3>
                  <div className="mt-3 space-y-2 text-xs">
                    {(plan.zones || []).map((z: any) => (
                      <div key={z.zone} className="flex flex-wrap items-center justify-between rounded-xl border border-slate-100 bg-slate-50 px-3.5 py-2.5">
                        <div>
                          <div className="font-bold text-slate-900">{z.zone}</div>
                          <div className="text-[11px] text-slate-500">{z.spec}</div>
                        </div>
                        <Badge tone="blue">{z.area_sqft.toLocaleString()} sqft ({z.share_pct}%)</Badge>
                      </div>
                    ))}
                  </div>
                </Card>

                <div className="grid gap-4 sm:grid-cols-2">
                  <Card className="p-5 text-xs space-y-2">
                    <div className="font-bold text-slate-900">Utility & Safety Checklist</div>
                    {(plan.utility_checklist || []).map((u: string, i: number) => (
                      <div key={i} className="text-slate-600">• {u}</div>
                    ))}
                  </Card>
                  <Card className="p-5 text-xs space-y-2 border-rose-200 bg-rose-50/40">
                    <div className="flex items-center gap-1.5 font-bold text-rose-800">
                      <AlertOctagon className="h-4 w-4" /> Mandatory Licensed Engineering Reviews
                    </div>
                    {(plan.engineering_review_flags || []).map((f: string, i: number) => (
                      <div key={i} className="text-rose-900">• {f}</div>
                    ))}
                  </Card>
                </div>
              </>
            )}
          </div>
        </div>
      </div>
    </AppShell>
  );
}
