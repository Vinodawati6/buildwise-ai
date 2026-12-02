"use client";

import React, { useState } from "react";
import { Calendar, Compass, Flame, ShieldAlert, Sun } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { AuthRequiredState, Badge, Card, DisclaimerBanner } from "@/components/ui";
import { useAuthProject } from "@/context/AuthProjectContext";
import { apiFetch } from "@/lib/api";

const DIRECTIONS = ["North", "Northeast", "East", "Southeast", "South", "Southwest", "West", "Northwest", "Center"];

export default function VastuPanchangaPage() {
  const { user, activeProject, loading } = useAuthProject();
  const [lang, setLang] = useState("en");
  const [vastuForm, setVastuForm] = useState({
    plot_direction: "East",
    main_entrance: "East",
    north_direction: "Top (0 deg)",
    kitchen_location: "Southeast",
    master_bedroom_location: "Southwest",
    other_bedrooms_location: "Northwest",
    pooja_room_location: "Northeast",
    bathroom_location: "Northwest",
    staircase_location: "South",
    water_tank_borewell: "Northeast",
    septic_tank_location: "Northwest",
    living_room_location: "Northeast",
  });
  const [vastuResult, setVastuResult] = useState<any>(null);

  const [panchangaForm, setPanchangaForm] = useState({
    target_date: new Date().toISOString().slice(0, 10),
    location_name: "Bengaluru, India",
    latitude: 12.9716,
    longitude: 77.5946,
    regional_calendar: "Amanta",
  });
  const [panchangaResult, setPanchangaResult] = useState<any>(null);
  const [busy, setBusy] = useState(false);

  if (!loading && !user) {
    return (
      <AppShell title="Vastu Shastra & Panchanga">
        <AuthRequiredState moduleName="Vastu & Panchanga Consultation" />
      </AppShell>
    );
  }

  const runVastu = async () => {
    if (!activeProject) return;
    setBusy(true);
    try {
      const res = await apiFetch("/vastu/analyze", {
        method: "POST",
        body: JSON.stringify({ project_id: activeProject.id, ...vastuForm, language: lang }),
      });
      setVastuResult(res);
    } finally {
      setBusy(false);
    }
  };

  const runPanchanga = async () => {
    setBusy(true);
    try {
      const res = await apiFetch("/panchanga/calculate", {
        method: "POST",
        body: JSON.stringify({
          project_id: activeProject?.id || null,
          ...panchangaForm,
          language: lang,
        }),
      });
      setPanchangaResult(res);
    } finally {
      setBusy(false);
    }
  };

  return (
    <AppShell
      title="Vastu Shastra & Panchanga Module"
      subtitle="Traditional directional layout analysis & astronomical Panchanga (English, Kannada & Hindi)"
    >
      <div className="space-y-6">
        <DisclaimerBanner text="Cultural Guidance Notice: Vastu Shastra and Panchanga represent traditional cultural practices, not scientifically proven engineering rules. Never compromise structural integrity, sanitation, ventilation, fire exits, or building codes." />

        {/* Language Selector */}
        <Card className="flex flex-wrap items-center justify-between gap-4 p-4">
          <div className="text-xs font-bold text-slate-700">
            Consultation Language (English / ಕನ್ನಡ / हिन्दी)
          </div>
          <div className="flex gap-2">
            {[
              { code: "en", label: "English" },
              { code: "kn", label: "ಕನ್ನಡ (Kannada)" },
              { code: "hi", label: "हिन्दी (Hindi)" },
            ].map((l) => (
              <button
                key={l.code}
                onClick={() => setLang(l.code)}
                className={`rounded-xl px-4 py-2 text-xs font-semibold transition ${
                  lang === l.code
                    ? "bg-navy-900 text-white"
                    : "border border-slate-200 bg-white text-slate-700"
                }`}
              >
                {l.label}
              </button>
            ))}
          </div>
        </Card>

        <div className="grid gap-6 lg:grid-cols-12">
          {/* Vastu Input Form */}
          <Card className="p-6 lg:col-span-5 space-y-4">
            <h2 className="flex items-center gap-2 text-base font-bold text-slate-900">
              <Compass className="h-4 w-4 text-emerald-600" />
              Vastu Room Placement Inputs
            </h2>
            <div className="grid grid-cols-2 gap-3 text-xs">
              {[
                ["plot_direction", "Plot Facing"],
                ["main_entrance", "Main Entrance"],
                ["kitchen_location", "Kitchen Location"],
                ["master_bedroom_location", "Master Bedroom"],
                ["other_bedrooms_location", "Other Bedrooms"],
                ["pooja_room_location", "Pooja Room"],
                ["living_room_location", "Living Room"],
                ["bathroom_location", "Bathrooms & Toilets"],
                ["staircase_location", "Staircase"],
                ["water_tank_borewell", "Water Sump / Borewell"],
                ["septic_tank_location", "Septic Tank"],
              ].map(([key, label]) => (
                <div key={key}>
                  <label className="font-semibold text-slate-700">{label}</label>
                  <select
                    value={(vastuForm as any)[key]}
                    onChange={(e) => setVastuForm({ ...vastuForm, [key]: e.target.value })}
                    className="mt-1 w-full rounded-xl border border-slate-300 px-2.5 py-2"
                  >
                    {DIRECTIONS.map((d) => (
                      <option key={d} value={d}>{d}</option>
                    ))}
                  </select>
                </div>
              ))}
            </div>
            <button
              onClick={runVastu}
              disabled={busy || !activeProject}
              className="w-full rounded-xl bg-navy-900 py-2.5 text-xs font-bold text-white hover:bg-navy-800 transition"
            >
              Analyze Vastu Alignment
            </button>
          </Card>

          {/* Vastu Results */}
          <Card className="p-6 lg:col-span-7 space-y-5">
            {!vastuResult ? (
              <div className="py-12 text-center text-sm text-slate-500">
                Select your plot & room directions on the left and click <strong>Analyze Vastu Alignment</strong>.
              </div>
            ) : (
              <>
                <div className="flex items-center justify-between">
                  <div>
                    <div className="text-xs font-semibold text-slate-500">Traditional Vastu Alignment Score</div>
                    <div className="text-3xl font-extrabold text-emerald-600">{vastuResult.overall_score} / 100</div>
                  </div>
                  <Badge tone="amber">Cultural Guidance Only</Badge>
                </div>

                {/* Kitchen Highlight */}
                <div className="rounded-2xl border border-amber-200 bg-amber-50/60 p-4 text-xs space-y-2">
                  <div className="flex items-center gap-2 font-bold text-amber-900">
                    <Flame className="h-4 w-4 text-amber-600" />
                    Kitchen Analysis: {vastuResult.kitchen_analysis.status}
                  </div>
                  <p className="text-slate-700"><strong>Preferred:</strong> {vastuResult.kitchen_analysis.preferred_zone} | <strong>Alternative:</strong> {vastuResult.kitchen_analysis.alternative_zone}</p>
                  <p className="text-slate-700"><strong>Stove & Cooking:</strong> {vastuResult.kitchen_analysis.stove_and_platform}</p>
                  <p className="text-slate-700"><strong>Sink & Water:</strong> {vastuResult.kitchen_analysis.sink_and_water}</p>
                  <p className="text-slate-700"><strong>Ventilation & Safety:</strong> {vastuResult.kitchen_analysis.ventilation_and_safety}</p>
                  <p className="rounded-lg bg-white p-2.5 font-medium text-navy-900">
                    {vastuResult.kitchen_analysis.multilingual?.[lang] || vastuResult.kitchen_analysis.multilingual?.en}
                  </p>
                </div>

                <div className="grid gap-2.5 sm:grid-cols-2">
                  {vastuResult.zone_assessments.map((z: any) => (
                    <div key={z.zone_key} className="rounded-xl border border-slate-200 p-3 text-xs">
                      <div className="flex items-center justify-between">
                        <span className="font-bold text-slate-900">{z.label}</span>
                        <Badge tone={z.status === "Optimal" ? "emerald" : z.status === "Acceptable" ? "blue" : "amber"}>
                          {z.selected_direction} ({z.status})
                        </Badge>
                      </div>
                      <p className="mt-1.5 text-[11px] text-slate-600">{z.guidance}</p>
                    </div>
                  ))}
                </div>

                <div className="rounded-xl bg-slate-900 p-4 text-xs text-slate-200 space-y-1">
                  <div className="flex items-center gap-1.5 font-bold text-amber-300">
                    <ShieldAlert className="h-4 w-4" /> Non-Negotiable Engineering Safety Notes
                  </div>
                  {vastuResult.engineering_safety_notes.map((n: string, i: number) => (
                    <div key={i}>• {n}</div>
                  ))}
                </div>
              </>
            )}
          </Card>
        </div>

        {/* Panchanga Section */}
        <Card className="p-6 space-y-5">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <h2 className="flex items-center gap-2 text-base font-bold text-slate-900">
                <Sun className="h-5 w-5 text-amber-500" />
                Astronomical Panchanga & Muhurta Explorer
              </h2>
              <p className="text-xs text-slate-500">
                Computes Sidereal Tithi, Vara, Nakshatra, Yoga, Karana & upcoming auspicious dates for Bhoomi Pooja, Foundation & Griha Pravesh.
              </p>
            </div>
            <button
              onClick={runPanchanga}
              disabled={busy}
              className="inline-flex items-center gap-2 rounded-xl bg-emerald-500 px-5 py-2.5 text-xs font-bold text-navy-950 hover:bg-emerald-400"
            >
              <Calendar className="h-4 w-4" /> Calculate Panchanga
            </button>
          </div>

          <div className="grid gap-3 sm:grid-cols-5 text-xs">
            <div>
              <label className="font-semibold text-slate-700">Reference Date</label>
              <input type="date" value={panchangaForm.target_date} onChange={(e) => setPanchangaForm({ ...panchangaForm, target_date: e.target.value })} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2" />
            </div>
            <div>
              <label className="font-semibold text-slate-700">City / Location</label>
              <input value={panchangaForm.location_name} onChange={(e) => setPanchangaForm({ ...panchangaForm, location_name: e.target.value })} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2" />
            </div>
            <div>
              <label className="font-semibold text-slate-700">Latitude</label>
              <input type="number" step="0.001" value={panchangaForm.latitude} onChange={(e) => setPanchangaForm({ ...panchangaForm, latitude: Number(e.target.value) })} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2" />
            </div>
            <div>
              <label className="font-semibold text-slate-700">Longitude</label>
              <input type="number" step="0.001" value={panchangaForm.longitude} onChange={(e) => setPanchangaForm({ ...panchangaForm, longitude: Number(e.target.value) })} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2" />
            </div>
            <div>
              <label className="font-semibold text-slate-700">Regional Calendar</label>
              <select value={panchangaForm.regional_calendar} onChange={(e) => setPanchangaForm({ ...panchangaForm, regional_calendar: e.target.value })} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2">
                <option value="Amanta">Amanta (Karnataka / South)</option>
                <option value="Purnimanta">Purnimanta (North India)</option>
              </select>
            </div>
          </div>

          {panchangaResult && (
            <div className="space-y-4">
              <div className="rounded-2xl bg-navy-900 p-5 text-white">
                <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-emerald-300">
                  <span>{panchangaResult.location_name} • {panchangaResult.target_date} • {panchangaResult.regional_calendar}</span>
                  <span>Source: {panchangaResult.calculation_source}</span>
                </div>
                <div className="mt-2 text-base font-bold">{panchangaResult.panchanga_data.summary}</div>
                <div className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-6 text-xs">
                  <div className="rounded-xl bg-white/10 p-2.5"><div className="text-slate-400">Tithi</div><div className="font-bold">{panchangaResult.panchanga_data.tithi}</div></div>
                  <div className="rounded-xl bg-white/10 p-2.5"><div className="text-slate-400">Vara</div><div className="font-bold">{panchangaResult.panchanga_data.vara}</div></div>
                  <div className="rounded-xl bg-white/10 p-2.5"><div className="text-slate-400">Nakshatra</div><div className="font-bold">{panchangaResult.panchanga_data.nakshatra}</div></div>
                  <div className="rounded-xl bg-white/10 p-2.5"><div className="text-slate-400">Yoga</div><div className="font-bold">{panchangaResult.panchanga_data.yoga}</div></div>
                  <div className="rounded-xl bg-white/10 p-2.5"><div className="text-slate-400">Karana</div><div className="font-bold">{panchangaResult.panchanga_data.karana}</div></div>
                  <div className="rounded-xl bg-white/10 p-2.5"><div className="text-slate-400">Rahu Kalam</div><div className="font-bold text-amber-300">{panchangaResult.panchanga_data.rahu_kalam}</div></div>
                </div>
              </div>

              <div>
                <div className="mb-2 text-xs font-bold text-slate-900">
                  Upcoming Auspicious Dates (Next 60 Days Scan)
                </div>
                <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
                  {panchangaResult.auspicious_dates.map((ad: any) => (
                    <div key={ad.date} className="rounded-xl border border-emerald-200 bg-emerald-50/50 p-3.5 text-xs">
                      <div className="flex items-center justify-between font-bold text-navy-900">
                        <span>{ad.date}</span>
                        <Badge tone="emerald">Score {ad.score}</Badge>
                      </div>
                      <div className="mt-1 text-slate-700">{ad.vara} • {ad.nakshatra}</div>
                      <div className="text-[11px] text-slate-500">{ad.tithi}</div>
                      <div className="mt-2 flex flex-wrap gap-1">
                        {ad.recommended_for.map((c: string) => (
                          <span key={c} className="rounded bg-white px-2 py-0.5 text-[10px] font-semibold text-emerald-800 border border-emerald-200">{c}</span>
                        ))}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
        </Card>
      </div>
    </AppShell>
  );
}
