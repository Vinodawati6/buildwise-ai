"use client";

import React, { useEffect, useState } from "react";
import { Compass, MapPin, Navigation, Truck } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { AuthRequiredState, Badge, Card, DisclaimerBanner } from "@/components/ui";
import { useAuthProject } from "@/context/AuthProjectContext";
import { apiFetch } from "@/lib/api";

export default function LocationIntelligencePage() {
  const { user, activeProject, loading } = useAuthProject();
  const [lat, setLat] = useState(12.9121);
  const [lon, setLon] = useState(77.6446);
  const [address, setAddress] = useState("HSR Layout, Bengaluru, Karnataka");
  const [city, setCity] = useState("Bengaluru");
  const [compareMode, setCompareMode] = useState(false);
  const [compLat, setCompLat] = useState(12.9698);
  const [compLon, setCompLon] = useState(77.7499);
  const [compLabel, setCompLabel] = useState("Whitefield Alternate Plot");
  const [report, setReport] = useState<any>(null);
  const [busy, setBusy] = useState(false);

  const gmapsKey = process.env.NEXT_PUBLIC_GOOGLE_MAPS_API_KEY;

  useEffect(() => {
    if (!activeProject) return;
    if (activeProject.location_data) {
      setLat(activeProject.location_data.latitude || 12.9121);
      setLon(activeProject.location_data.longitude || 77.6446);
      setAddress(activeProject.location_data.formatted_address || activeProject.address);
    }
    setCity(activeProject.city || "Bengaluru");
  }, [activeProject]);

  if (!loading && !user) {
    return (
      <AppShell title="Location Intelligence">
        <AuthRequiredState moduleName="Location Intelligence" />
      </AppShell>
    );
  }

  const runAnalysis = async () => {
    if (!activeProject) return;
    setBusy(true);
    try {
      const res = await apiFetch("/location/analyze", {
        method: "POST",
        body: JSON.stringify({
          project_id: activeProject.id,
          latitude: lat,
          longitude: lon,
          address,
          city,
          compare_latitude: compareMode ? compLat : null,
          compare_longitude: compareMode ? compLon : null,
          compare_label: compareMode ? compLabel : null,
        }),
      });
      setReport(res);
    } finally {
      setBusy(false);
    }
  };

  // Interactive OpenStreetMap embed URL (free fallback) vs Google Maps embed when key is present
  const mapUrl = gmapsKey
    ? `https://www.google.com/maps/embed/v1/view?key=${gmapsKey}&center=${lat},${lon}&zoom=15&maptype=satellite`
    : `https://www.openstreetmap.org/export/embed.html?bbox=${lon - 0.015}%2C${lat - 0.012}%2C${lon + 0.015}%2C${lat + 0.012}&layer=mapnik&marker=${lat}%2C${lon}`;

  return (
    <AppShell
      title="Google Maps & Land Location Intelligence"
      subtitle="Plot coordinates, surrounding infrastructure, construction material suppliers & suitability comparison"
    >
      <div className="space-y-6">
        <DisclaimerBanner text="Google Maps / OpenStreetMap imagery does NOT establish legal title, zoning approval, structural soil bearing capacity, or exact construction rates. Always conduct legal EC verification and physical site/soil testing." />

        <div className="grid gap-6 lg:grid-cols-12">
          <Card className="p-6 lg:col-span-5 space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="flex items-center gap-2 text-sm font-bold text-slate-900">
                <MapPin className="h-4 w-4 text-emerald-600" />
                Site Coordinates & Search
              </h2>
              <Badge tone={gmapsKey ? "emerald" : "blue"}>
                {gmapsKey ? "Google Maps API Active" : "OSM Fallback Map"}
              </Badge>
            </div>

            <div className="space-y-3 text-xs">
              <div>
                <label className="font-semibold text-slate-700">Address / Locality</label>
                <input value={address} onChange={(e) => setAddress(e.target.value)} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2" />
              </div>
              <div className="grid grid-cols-3 gap-2">
                <div>
                  <label className="font-semibold text-slate-700">City</label>
                  <input value={city} onChange={(e) => setCity(e.target.value)} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2" />
                </div>
                <div>
                  <label className="font-semibold text-slate-700">Latitude</label>
                  <input type="number" step="0.0001" value={lat} onChange={(e) => setLat(Number(e.target.value))} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2" />
                </div>
                <div>
                  <label className="font-semibold text-slate-700">Longitude</label>
                  <input type="number" step="0.0001" value={lon} onChange={(e) => setLon(Number(e.target.value))} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2" />
                </div>
              </div>

              <div className="flex flex-wrap gap-2 pt-1">
                {[
                  { label: "Bengaluru HSR", la: 12.9121, lo: 77.6446, c: "Bengaluru" },
                  { label: "Mysuru Vijayanagar", la: 12.3186, lo: 76.6025, c: "Mysuru" },
                  { label: "Pune Hinjewadi", la: 18.5913, lo: 73.7389, c: "Pune" },
                  { label: "Hyderabad Gachibowli", la: 17.4401, lo: 78.3489, c: "Hyderabad" },
                ].map((preset) => (
                  <button
                    key={preset.label}
                    type="button"
                    onClick={() => { setLat(preset.la); setLon(preset.lo); setCity(preset.c); setAddress(preset.label); }}
                    className="rounded-lg border border-slate-200 bg-slate-50 px-2.5 py-1 text-[11px] font-medium hover:bg-slate-100"
                  >
                    {preset.label}
                  </button>
                ))}
              </div>

              <label className="flex items-center gap-2 pt-2 font-semibold text-slate-700">
                <input type="checkbox" checked={compareMode} onChange={(e) => setCompareMode(e.target.checked)} />
                Compare with Alternate Plot Location
              </label>

              {compareMode && (
                <div className="grid grid-cols-3 gap-2 rounded-xl bg-slate-50 p-3">
                  <input placeholder="Label" value={compLabel} onChange={(e) => setCompLabel(e.target.value)} className="col-span-3 rounded-lg border border-slate-300 px-2.5 py-1.5" />
                  <input type="number" step="0.0001" value={compLat} onChange={(e) => setCompLat(Number(e.target.value))} className="rounded-lg border border-slate-300 px-2.5 py-1.5" />
                  <input type="number" step="0.0001" value={compLon} onChange={(e) => setCompLon(Number(e.target.value))} className="rounded-lg border border-slate-300 px-2.5 py-1.5" />
                </div>
              )}

              <button
                onClick={runAnalysis}
                disabled={busy || !activeProject}
                className="flex w-full items-center justify-center gap-2 rounded-xl bg-navy-900 py-2.5 text-xs font-bold text-white hover:bg-navy-800"
              >
                <Navigation className="h-4 w-4 text-emerald-400" />
                {busy ? "Analyzing Site..." : "Generate Location Intelligence Report"}
              </button>
            </div>
          </Card>

          {/* Interactive Map Frame */}
          <Card className="lg:col-span-7 overflow-hidden">
            <div className="border-b border-slate-200 px-5 py-3 flex items-center justify-between text-xs">
              <span className="font-bold text-slate-800">Interactive Map & Plot Marker</span>
              <span className="text-slate-500">GPS: {lat.toFixed(4)}, {lon.toFixed(4)}</span>
            </div>
            <iframe
              title="Plot Location Map"
              src={mapUrl}
              className="h-[370px] w-full border-0"
              loading="lazy"
            />
          </Card>
        </div>

        {report && (
          <Card className="p-6 space-y-5">
            <div className="flex flex-wrap items-center justify-between gap-4">
              <div>
                <h3 className="text-base font-extrabold text-slate-900">
                  Location Intelligence Report
                </h3>
                <p className="text-xs text-slate-600">{report.formatted_address}</p>
                <p className="text-[11px] text-slate-400">Source: {report.data_source}</p>
              </div>
              <div className="text-right">
                <div className="text-xs text-slate-500">Accessibility Score</div>
                <div className="text-2xl font-extrabold text-emerald-600">{report.accessibility_score} / 100</div>
              </div>
            </div>

            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4 text-xs">
              {Object.entries(report.nearby_facilities || {}).map(([cat, items]: [string, any]) => (
                <div key={cat} className="rounded-xl border border-slate-200 p-3.5">
                  <div className="font-bold uppercase tracking-wider text-navy-900">{cat}</div>
                  <ul className="mt-2 space-y-1 text-slate-600">
                    {(items || []).map((it: string, idx: number) => (
                      <li key={idx}>• {it}</li>
                    ))}
                  </ul>
                </div>
              ))}
            </div>

            <div className="grid gap-4 sm:grid-cols-2 text-xs">
              <div className="rounded-xl bg-slate-50 p-4 space-y-1.5">
                <div className="flex items-center gap-1.5 font-bold text-slate-900">
                  <Truck className="h-4 w-4 text-emerald-600" /> Nearby Material Suppliers
                </div>
                {(report.nearby_suppliers || []).map((s: any, i: number) => (
                  <div key={i} className="flex justify-between text-slate-700">
                    <span>{s.name} ({s.category})</span>
                    <span className="font-semibold">{s.distance_km} km</span>
                  </div>
                ))}
              </div>
              <div className="rounded-xl bg-slate-50 p-4 space-y-1.5">
                <div className="flex items-center gap-1.5 font-bold text-slate-900">
                  <Compass className="h-4 w-4 text-sky-600" /> Connectivity, Risk & Zoning
                </div>
                <p className="text-slate-600"><strong>Road:</strong> {report.road_connectivity}</p>
                <p className="text-slate-600"><strong>Environmental:</strong> {report.flood_environmental_risk}</p>
                <p className="text-slate-600"><strong>Zoning:</strong> {report.zoning_notes}</p>
              </div>
            </div>

            {report.comparison && (
              <div className="rounded-xl border border-sky-200 bg-sky-50 p-4 text-xs">
                <div className="font-bold text-sky-900">Site-to-Site Comparison</div>
                <p className="mt-1 text-sky-800">
                  Distance between sites: <strong>{report.comparison.distance_between_sites_km} km</strong> |{" "}
                  Primary Score: <strong>{report.comparison.primary_accessibility_score}</strong> vs{" "}
                  Alternate Score: <strong>{report.comparison.secondary_accessibility_score}</strong>
                </p>
                <p className="mt-1 font-medium text-navy-900">{report.comparison.verdict}</p>
              </div>
            )}
          </Card>
        )}
      </div>
    </AppShell>
  );
}
