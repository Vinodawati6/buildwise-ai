"use client";

import React, { useEffect, useState } from "react";
import { Building, CheckSquare, Scale, Search } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { AuthRequiredState, Badge, Card, DisclaimerBanner } from "@/components/ui";
import { useAuthProject } from "@/context/AuthProjectContext";
import { apiFetch, formatCompactINR, formatINR } from "@/lib/api";

export default function PropertiesPage() {
  const { user, activeProject, loading } = useAuthProject();
  const [listings, setListings] = useState<any[]>([]);
  const [selectedIds, setSelectedIds] = useState<number[]>([]);
  const [comparison, setComparison] = useState<any>(null);
  const [decisionMatrix, setDecisionMatrix] = useState<any>(null);

  const [filters, setFilters] = useState({
    city: "",
    property_type: "All",
    max_price: "",
    min_bedrooms: "0",
  });

  const [hvfForm, setHvfForm] = useState({
    city: "Bengaluru",
    built_up_area_sqft: 1500,
    plot_area_sqft: 1200,
    plot_cost_per_sqft: 5200,
    construction_cost_per_sqft: 2150,
    ready_flat_price_inr: 9600000,
    existing_house_price_inr: 10800000,
    down_payment_inr: 2000000,
  });

  const loadListings = async () => {
    const qs = new URLSearchParams();
    if (filters.city) qs.set("city", filters.city);
    if (filters.property_type !== "All") qs.set("property_type", filters.property_type);
    if (filters.max_price) qs.set("max_price", filters.max_price);
    if (filters.min_bedrooms !== "0") qs.set("min_bedrooms", filters.min_bedrooms);
    const data = await apiFetch<any[]>(`/properties/listings?${qs.toString()}`);
    setListings(data);
  };

  useEffect(() => {
    loadListings();
  }, []);

  if (!loading && !user) {
    return (
      <AppShell title="Property Finder & Home vs Flat Engine">
        <AuthRequiredState moduleName="Property Discovery & Comparison" />
      </AppShell>
    );
  }

  const toggleSelect = (id: number) => {
    setSelectedIds((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]
    );
  };

  const compareSelected = async () => {
    if (!activeProject || selectedIds.length < 2) return;
    const res = await apiFetch("/properties/compare", {
      method: "POST",
      body: JSON.stringify({ project_id: activeProject.id, property_ids: selectedIds }),
    });
    setComparison(res);
  };

  const runDecisionEngine = async () => {
    if (!activeProject) return;
    const res = await apiFetch("/properties/home-vs-flat", {
      method: "POST",
      body: JSON.stringify({ project_id: activeProject.id, ...hvfForm }),
    });
    setDecisionMatrix(res);
  };

  return (
    <AppShell
      title="Real Estate Finder & Home vs Flat vs Plot Engine"
      subtitle="Search sample RERA-annotated listings, compare 3+ properties & evaluate Buy vs Build"
    >
      <div className="space-y-6">
        <DisclaimerBanner text="DEMO SAMPLE LISTINGS: No live MLS/real-estate partner feed is connected. All listings below are clearly marked sample data for comparison workflow demonstration. Always verify RERA registration and legal title independently." />

        {/* Search Filters */}
        <Card className="p-5">
          <div className="grid gap-3 sm:grid-cols-5 text-xs">
            <input
              placeholder="Filter by City (e.g. Bengaluru)"
              value={filters.city}
              onChange={(e) => setFilters({ ...filters, city: e.target.value })}
              className="rounded-xl border border-slate-300 px-3 py-2"
            />
            <select
              value={filters.property_type}
              onChange={(e) => setFilters({ ...filters, property_type: e.target.value })}
              className="rounded-xl border border-slate-300 px-3 py-2"
            >
              <option value="All">All Property Types</option>
              <option>Residential Plot</option>
              <option>Ready-to-Move Flat</option>
              <option>Under-Construction Apartment</option>
              <option>Independent House</option>
              <option>Villa</option>
              <option>Commercial</option>
              <option>Industrial Land</option>
            </select>
            <input
              type="number"
              placeholder="Max Price (INR)"
              value={filters.max_price}
              onChange={(e) => setFilters({ ...filters, max_price: e.target.value })}
              className="rounded-xl border border-slate-300 px-3 py-2"
            />
            <select
              value={filters.min_bedrooms}
              onChange={(e) => setFilters({ ...filters, min_bedrooms: e.target.value })}
              className="rounded-xl border border-slate-300 px-3 py-2"
            >
              <option value="0">Any BHK</option>
              <option value="2">2+ BHK</option>
              <option value="3">3+ BHK</option>
              <option value="4">4+ BHK</option>
            </select>
            <button
              onClick={loadListings}
              className="inline-flex items-center justify-center gap-1.5 rounded-xl bg-navy-900 px-4 py-2 font-bold text-white"
            >
              <Search className="h-3.5 w-3.5" /> Filter Listings
            </button>
          </div>
        </Card>

        {/* Property Cards */}
        <div className="flex items-center justify-between">
          <div className="text-sm font-bold text-slate-900">
            Listings ({listings.length}) — Select 2 or 3+ to Compare
          </div>
          <button
            onClick={compareSelected}
            disabled={selectedIds.length < 2 || !activeProject}
            className="inline-flex items-center gap-2 rounded-xl bg-emerald-500 px-4 py-2 text-xs font-bold text-navy-950 disabled:opacity-40"
          >
            <CheckSquare className="h-4 w-4" />
            Compare Selected ({selectedIds.length})
          </button>
        </div>

        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {listings.map((p) => {
            const checked = selectedIds.includes(p.id);
            return (
              <Card
                key={p.id}
                className={`p-5 transition ${checked ? "border-emerald-500 ring-2 ring-emerald-500/20" : ""}`}
              >
                <div className="flex items-start justify-between gap-2">
                  <Badge tone="amber">Sample Dataset</Badge>
                  <button
                    onClick={() => toggleSelect(p.id)}
                    className={`rounded-lg px-2.5 py-1 text-xs font-semibold ${
                      checked ? "bg-emerald-600 text-white" : "border border-slate-300 text-slate-700"
                    }`}
                  >
                    {checked ? "Selected" : "Compare"}
                  </button>
                </div>
                <h3 className="mt-3 text-sm font-bold text-slate-900">{p.title}</h3>
                <p className="mt-1 text-xs text-slate-500">
                  {p.property_type} • {p.locality}, {p.city}
                </p>
                <div className="mt-3 flex items-baseline justify-between">
                  <span className="text-xl font-extrabold text-navy-900">{formatCompactINR(p.price_inr)}</span>
                  <span className="text-xs font-semibold text-emerald-700">{formatINR(p.price_per_sqft)}/sqft</span>
                </div>
                <div className="mt-2 text-xs text-slate-600">
                  Area: {p.area_sqft} sqft • {p.bedrooms ? `${p.bedrooms} BHK • ` : ""}
                  {p.ready_to_move ? "Ready to Move" : "Under Construction"}
                </div>
                <div className="mt-2 text-[11px] text-slate-500">
                  School {p.distance_school_km}km • Hospital {p.distance_hospital_km}km • Work {p.distance_workplace_km}km
                </div>
                <div className="mt-2 text-[11px] text-slate-400">
                  Builder: {p.builder_name} | RERA: {p.rera_id}
                </div>
              </Card>
            );
          })}
        </div>

        {comparison && (
          <Card className="p-6 space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="flex items-center gap-2 text-base font-bold text-slate-900">
                <Building className="h-4 w-4 text-emerald-600" />
                Side-by-Side Property Comparison
              </h3>
              <Badge tone="amber">Sample Comparison</Badge>
            </div>
            <p className="text-xs font-medium text-emerald-800 bg-emerald-50 p-3 rounded-xl">
              {comparison.recommendation_summary}
            </p>
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-slate-200 text-slate-500">
                    <th className="py-2 pr-3">Property</th>
                    <th className="py-2 pr-3">Base Price</th>
                    <th className="py-2 pr-3">Add&apos;l Expenses</th>
                    <th className="py-2 pr-3">All-In Cost</th>
                    <th className="py-2 pr-3">Area</th>
                    <th className="py-2 pr-3">Accessibility</th>
                    <th className="py-2">Budget Fit</th>
                  </tr>
                </thead>
                <tbody>
                  {comparison.items.map((it: any) => (
                    <tr key={it.id} className="border-b border-slate-100">
                      <td className="py-2.5 pr-3 font-bold text-slate-900">{it.title}</td>
                      <td className="py-2.5 pr-3">{formatCompactINR(it.total_cost_inr)}</td>
                      <td className="py-2.5 pr-3">{formatCompactINR(it.estimated_additional_expenses_inr)}</td>
                      <td className="py-2.5 pr-3 font-bold text-navy-900">{formatCompactINR(it.all_in_cost_inr)}</td>
                      <td className="py-2.5 pr-3">{it.area_sqft} sqft</td>
                      <td className="py-2.5 pr-3">{it.accessibility}</td>
                      <td className="py-2.5"><Badge tone={it.budget_affordability === "Within Budget" ? "emerald" : "rose"}>{it.budget_affordability}</Badge></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>
        )}

        {/* AI Home vs Flat vs Plot Decision Engine */}
        <Card className="p-6 space-y-5">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h2 className="flex items-center gap-2 text-base font-extrabold text-slate-900">
                <Scale className="h-5 w-5 text-sky-600" />
                AI Home vs Flat vs Plot Decision Engine
              </h2>
              <p className="text-xs text-slate-500">
                Compare buying a Ready Flat vs Plot + Custom Construction vs Existing House vs Phased Build vs Alternate Locality
              </p>
            </div>
            <button
              onClick={runDecisionEngine}
              disabled={!activeProject}
              className="rounded-xl bg-navy-900 px-5 py-2.5 text-xs font-bold text-white hover:bg-navy-800"
            >
              Generate Personalized Comparison
            </button>
          </div>

          <div className="grid gap-3 sm:grid-cols-4 text-xs">
            <div><label className="font-semibold text-slate-700">Built-up Area (sqft)</label><input type="number" value={hvfForm.built_up_area_sqft} onChange={(e) => setHvfForm({ ...hvfForm, built_up_area_sqft: Number(e.target.value) })} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-1.5" /></div>
            <div><label className="font-semibold text-slate-700">Plot Rate (₹/sqft)</label><input type="number" value={hvfForm.plot_cost_per_sqft} onChange={(e) => setHvfForm({ ...hvfForm, plot_cost_per_sqft: Number(e.target.value) })} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-1.5" /></div>
            <div><label className="font-semibold text-slate-700">Ready Flat Price (INR)</label><input type="number" value={hvfForm.ready_flat_price_inr} onChange={(e) => setHvfForm({ ...hvfForm, ready_flat_price_inr: Number(e.target.value) })} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-1.5" /></div>
            <div><label className="font-semibold text-slate-700">Down Payment (INR)</label><input type="number" value={hvfForm.down_payment_inr} onChange={(e) => setHvfForm({ ...hvfForm, down_payment_inr: Number(e.target.value) })} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-1.5" /></div>
          </div>

          {decisionMatrix && (
            <div className="space-y-4">
              <div className="rounded-xl bg-sky-50 p-3.5 text-xs font-medium text-sky-900">
                {decisionMatrix.recommendation_summary}
              </div>
              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs">
                  <thead>
                    <tr className="border-b border-slate-200 text-slate-500">
                      <th className="py-2 pr-3">Strategy</th>
                      <th className="py-2 pr-3">All-In Cost</th>
                      <th className="py-2 pr-3">Est. EMI/mo</th>
                      <th className="py-2 pr-3">Maint./mo</th>
                      <th className="py-2 pr-3">Move-in</th>
                      <th className="py-2 pr-3">Carpet Area</th>
                      <th className="py-2">Key Risks & Legal Notes</th>
                    </tr>
                  </thead>
                  <tbody>
                    {decisionMatrix.options.map((opt: any) => (
                      <tr key={opt.option} className="border-b border-slate-100 align-top">
                        <td className="py-2.5 pr-3 font-bold text-slate-900">{opt.option}</td>
                        <td className="py-2.5 pr-3 font-semibold">{formatCompactINR(opt.total_all_in_cost_inr)}</td>
                        <td className="py-2.5 pr-3">{formatINR(opt.monthly_emi_inr)}</td>
                        <td className="py-2.5 pr-3">{formatINR(opt.monthly_maintenance_inr)}</td>
                        <td className="py-2.5 pr-3">{opt.time_to_move_in_months} mo</td>
                        <td className="py-2.5 pr-3">{opt.usable_carpet_sqft} sqft</td>
                        <td className="py-2.5 text-[11px] text-slate-600">{opt.legal_regulatory_notes} {opt.long_term_risks}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </Card>
      </div>
    </AppShell>
  );
}
