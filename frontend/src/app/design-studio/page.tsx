"use client";

import React, { useEffect, useState } from "react";
import { Check, Layers, PencilRuler, RefreshCw, Sparkles } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { AuthRequiredState, Badge, Card, DisclaimerBanner } from "@/components/ui";
import { useAuthProject } from "@/context/AuthProjectContext";
import { apiFetch, formatCompactINR } from "@/lib/api";

export default function DesignStudioPage() {
  const { user, activeProject, loading } = useAuthProject();
  const [designs, setDesigns] = useState<any[]>([]);
  const [selectedIdx, setSelectedIdx] = useState(0);
  const [activeFloor, setActiveFloor] = useState(0);
  const [generating, setGenerating] = useState(false);

  const [form, setForm] = useState({
    plot_width_ft: 30,
    plot_length_ft: 40,
    floors: 2,
    bedrooms: 3,
    bathrooms: 3,
    kitchen_type: "Semi-Open Modular",
    living_layout: "Open Living + Dining",
    dining_layout: "Integrated 6-Seater",
    balconies: 2,
    has_garden: true,
    parking_slots: 1,
    staircase_type: "Internal Dog-Legged",
    architectural_style: "Modern",
    interior_style: "Warm Contemporary",
    lighting_ventilation: "Cross-ventilation + East skylight",
    preferred_orientation: "East",
    budget_inr: 4200000,
    use_ai_image: false,
  });

  useEffect(() => {
    if (!activeProject) return;
    setForm((prev) => ({
      ...prev,
      plot_width_ft: activeProject.land_property?.width_ft || 30,
      plot_length_ft: activeProject.land_property?.length_ft || 40,
      floors: activeProject.floors || 2,
      bedrooms: activeProject.building_requirement?.bedrooms || 3,
      bathrooms: activeProject.building_requirement?.bathrooms || 3,
      architectural_style: activeProject.architectural_style || "Modern",
      preferred_orientation: activeProject.land_property?.plot_orientation || "East",
      budget_inr: activeProject.available_budget || 4200000,
    }));
    apiFetch<any[]>(`/design/project/${activeProject.id}`)
      .then((rows) => {
        setDesigns(rows);
        setSelectedIdx(0);
      })
      .catch(() => {});
  }, [activeProject]);

  if (!loading && !user) {
    return (
      <AppShell title="AI Architectural Design Studio">
        <AuthRequiredState moduleName="AI Design Studio" />
      </AppShell>
    );
  }

  const handleGenerate = async () => {
    if (!activeProject) return;
    setGenerating(true);
    try {
      const res = await apiFetch<any[]>("/design/generate", {
        method: "POST",
        body: JSON.stringify({
          project_id: activeProject.id,
          ...form,
          generate_alternatives: true,
        }),
      });
      setDesigns((prev) => [...res, ...prev]);
      setSelectedIdx(1); // Balanced default
      setActiveFloor(0);
    } finally {
      setGenerating(false);
    }
  };

  const handleSelectDesign = async (id: number) => {
    await apiFetch(`/design/${id}/select`, { method: "POST" });
    setDesigns((prev) => prev.map((d) => ({ ...d, is_selected: d.id === id })));
  };

  const current = designs[selectedIdx];
  const floorPlan = current?.floor_plans?.[activeFloor];

  return (
    <AppShell
      title="AI Architectural Design Studio"
      subtitle="Parametric 2D CAD floor plans, room geometry, interior concepts & budget-matched alternatives"
    >
      <div className="space-y-6">
        <DisclaimerBanner text="CONCEPTUAL DESIGN ONLY: Parametric CAD schematics and AI visual concepts are planning aids and must NOT be treated as approved structural or municipal construction drawings." />

        <div className="grid gap-6 lg:grid-cols-12">
          {/* Controls Panel */}
          <Card className="p-5 lg:col-span-4 space-y-4">
            <h2 className="flex items-center gap-2 text-sm font-bold text-slate-900">
              <PencilRuler className="h-4 w-4 text-emerald-600" />
              Architectural Parameters
            </h2>

            <div className="grid grid-cols-2 gap-3 text-xs">
              <div>
                <label className="font-semibold text-slate-700">Width (ft)</label>
                <input type="number" value={form.plot_width_ft} onChange={(e) => setForm({ ...form, plot_width_ft: Number(e.target.value) })} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2" />
              </div>
              <div>
                <label className="font-semibold text-slate-700">Length (ft)</label>
                <input type="number" value={form.plot_length_ft} onChange={(e) => setForm({ ...form, plot_length_ft: Number(e.target.value) })} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2" />
              </div>
              <div>
                <label className="font-semibold text-slate-700">Floors</label>
                <input type="number" min={1} max={6} value={form.floors} onChange={(e) => setForm({ ...form, floors: Number(e.target.value) })} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2" />
              </div>
              <div>
                <label className="font-semibold text-slate-700">Bedrooms</label>
                <input type="number" min={1} max={10} value={form.bedrooms} onChange={(e) => setForm({ ...form, bedrooms: Number(e.target.value) })} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2" />
              </div>
              <div>
                <label className="font-semibold text-slate-700">Bathrooms</label>
                <input type="number" min={1} max={10} value={form.bathrooms} onChange={(e) => setForm({ ...form, bathrooms: Number(e.target.value) })} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2" />
              </div>
              <div>
                <label className="font-semibold text-slate-700">Orientation</label>
                <select value={form.preferred_orientation} onChange={(e) => setForm({ ...form, preferred_orientation: e.target.value })} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2">
                  <option>East</option><option>North</option><option>West</option><option>South</option>
                </select>
              </div>
              <div>
                <label className="font-semibold text-slate-700">Architectural Style</label>
                <select value={form.architectural_style} onChange={(e) => setForm({ ...form, architectural_style: e.target.value })} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2">
                  <option>Modern</option><option>Contemporary</option><option>Minimalist</option><option>Traditional</option><option>Luxury</option>
                </select>
              </div>
              <div>
                <label className="font-semibold text-slate-700">Interior Style</label>
                <select value={form.interior_style} onChange={(e) => setForm({ ...form, interior_style: e.target.value })} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2">
                  <option>Warm Contemporary</option><option>Japandi Minimalist</option><option>Classic Indian Wood</option><option>Modern Luxury</option>
                </select>
              </div>
              <div className="col-span-2">
                <label className="font-semibold text-slate-700">Kitchen Type</label>
                <select value={form.kitchen_type} onChange={(e) => setForm({ ...form, kitchen_type: e.target.value })} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2">
                  <option>Semi-Open Modular</option><option>Closed Traditional</option><option>Open Island Kitchen</option><option>Parallel Galley</option>
                </select>
              </div>
              <div className="col-span-2">
                <label className="font-semibold text-slate-700">Budget Target (INR)</label>
                <input type="number" value={form.budget_inr} onChange={(e) => setForm({ ...form, budget_inr: Number(e.target.value) })} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2" />
              </div>
            </div>

            <button
              onClick={handleGenerate}
              disabled={generating || !activeProject}
              className="flex w-full items-center justify-center gap-2 rounded-xl bg-navy-900 py-3 text-xs font-bold text-white hover:bg-navy-800 disabled:opacity-50 transition"
            >
              {generating ? <RefreshCw className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4 text-emerald-400" />}
              {generating ? "Generating 3 Variants..." : "Generate 3 Alternative Designs"}
            </button>
          </Card>

          {/* Main Blueprint & Concept Viewport */}
          <div className="lg:col-span-8 space-y-5">
            {designs.length === 0 ? (
              <Card className="p-12 text-center">
                <Layers className="mx-auto h-10 w-10 text-slate-400" />
                <h3 className="mt-3 text-base font-bold text-slate-900">No Designs Generated Yet</h3>
                <p className="mt-1 text-xs text-slate-500">
                  Adjust plot dimensions and click &ldquo;Generate 3 Alternative Designs&rdquo; to create Compact, Balanced, and Spacious CAD floor plans.
                </p>
              </Card>
            ) : (
              <>
                {/* Variant Selector */}
                <div className="flex flex-wrap items-center gap-2">
                  {designs.slice(0, 6).map((d, idx) => (
                    <button
                      key={d.id}
                      onClick={() => { setSelectedIdx(idx); setActiveFloor(0); }}
                      className={`rounded-xl border px-3.5 py-2 text-xs font-semibold transition ${
                        idx === selectedIdx
                          ? "border-emerald-500 bg-emerald-50 text-emerald-900"
                          : "border-slate-200 bg-white text-slate-600 hover:bg-slate-50"
                      }`}
                    >
                      {d.variant_tier} • {d.built_up_area_sqft.toFixed(0)} sqft • {formatCompactINR(d.estimated_cost)}
                    </button>
                  ))}
                </div>

                {current && (
                  <Card className="p-6 space-y-5">
                    <div className="flex flex-wrap items-start justify-between gap-3">
                      <div>
                        <div className="flex items-center gap-2">
                          <h3 className="text-lg font-extrabold text-slate-900">{current.title}</h3>
                          {current.is_selected && <Badge tone="emerald">Primary Plan</Badge>}
                        </div>
                        <p className="mt-1 text-xs text-slate-600">{current.concept_summary}</p>
                        <p className="mt-1 text-[11px] text-slate-400">Engine: {current.generation_mode}</p>
                      </div>
                      <button
                        onClick={() => handleSelectDesign(current.id)}
                        className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-500 px-4 py-2 text-xs font-bold text-navy-950"
                      >
                        <Check className="h-3.5 w-3.5" /> Set as Primary Design
                      </button>
                    </div>

                    {/* Floor Tabs */}
                    <div className="flex gap-2 border-b border-slate-200 pb-3">
                      {current.floor_plans?.map((fp: any, i: number) => (
                        <button
                          key={fp.id}
                          onClick={() => setActiveFloor(i)}
                          className={`rounded-lg px-3 py-1.5 text-xs font-semibold ${
                            i === activeFloor ? "bg-navy-900 text-white" : "bg-slate-100 text-slate-700"
                          }`}
                        >
                          {fp.floor_label} ({fp.total_area_sqft.toFixed(0)} sqft)
                        </button>
                      ))}
                    </div>

                    {/* Scaled SVG CAD Schematic */}
                    {floorPlan && (
                      <div className="grid gap-5 lg:grid-cols-12">
                        <div
                          className="lg:col-span-7 rounded-2xl border border-slate-200 bg-slate-50 p-2"
                          dangerouslySetInnerHTML={{ __html: floorPlan.svg_markup }}
                        />
                        <div className="lg:col-span-5 space-y-2 max-h-[380px] overflow-y-auto">
                          <div className="text-xs font-bold text-slate-900">Room Schedule & Furniture</div>
                          {floorPlan.rooms?.map((r: any) => (
                            <div key={r.id} className="rounded-xl border border-slate-200 p-3 text-xs">
                              <div className="flex justify-between font-bold text-slate-900">
                                <span>{r.name}</span>
                                <span>{r.width_ft.toFixed(1)}&apos; x {r.length_ft.toFixed(1)}&apos;</span>
                              </div>
                              <div className="mt-1 text-[11px] text-slate-500">
                                Area: {r.area_sqft.toFixed(0)} sqft • Zone: {r.vastu_zone}
                              </div>
                              <div className="mt-1 text-[11px] text-emerald-700">
                                Furniture: {(r.furniture_items || []).join(", ")}
                              </div>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}

                    {/* Concept Details Grid (Exterior, Kitchen, Bedroom, Bath, Landscaping) */}
                    <div className="grid gap-4 sm:grid-cols-2">
                      <div className="rounded-xl bg-slate-50 p-4 text-xs">
                        <div className="font-bold text-slate-900">3D Exterior & Elevation Concept</div>
                        <p className="mt-1 text-slate-600">{current.exterior_concept?.facade_palette}</p>
                        <p className="mt-1 text-slate-500">{current.elevation_design?.primary_elevation}</p>
                      </div>
                      <div className="rounded-xl bg-slate-50 p-4 text-xs">
                        <div className="font-bold text-slate-900">Kitchen & Utility Layout</div>
                        <p className="mt-1 text-slate-600">{current.kitchen_layout?.work_triangle_ft}</p>
                        <p className="mt-1 text-slate-500">{current.kitchen_layout?.utility_integration}</p>
                      </div>
                      <div className="rounded-xl bg-slate-50 p-4 text-xs">
                        <div className="font-bold text-slate-900">Landscaping & Rainwater Concept</div>
                        <p className="mt-1 text-slate-600">{current.landscaping_concept?.front_setback}</p>
                        <p className="mt-1 text-slate-500">{current.landscaping_concept?.rainwater_harvesting}</p>
                      </div>
                      <div className="rounded-xl bg-slate-50 p-4 text-xs">
                        <div className="font-bold text-slate-900">Bathrooms & Interiors</div>
                        <p className="mt-1 text-slate-600">{current.bathroom_designs?.[0]?.flooring} • {current.bathroom_designs?.[0]?.fixtures}</p>
                        <p className="mt-1 text-slate-500">Interior Palette: {current.room_interior_concepts?.[0]?.palette}</p>
                      </div>
                    </div>
                  </Card>
                )}
              </>
            )}
          </div>
        </div>
      </div>
    </AppShell>
  );
}
