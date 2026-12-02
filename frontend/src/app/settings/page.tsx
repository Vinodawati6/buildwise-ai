"use client";

import React, { useEffect, useState } from "react";
import { CheckCircle2, Cpu, Save, UserCheck } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { AuthRequiredState, Badge, Card } from "@/components/ui";
import { useAuthProject } from "@/context/AuthProjectContext";
import { apiFetch } from "@/lib/api";

export default function SettingsPage() {
  const { user, loading, refreshSession } = useAuthProject();
  const [sys, setSys] = useState<any>(null);
  const [savedMsg, setSavedMsg] = useState("");
  const [form, setForm] = useState({
    full_name: "",
    phone: "",
    preferred_language: "en",
    preferred_unit: "sqft",
    city: "Bengaluru",
    state: "Karnataka",
    country: "India",
  });

  useEffect(() => {
    apiFetch("/auth/system-status").then(setSys).catch(() => {});
  }, []);

  useEffect(() => {
    if (!user) return;
    setForm({
      full_name: user.full_name || "",
      phone: user.profile?.phone || "",
      preferred_language: user.profile?.preferred_language || "en",
      preferred_unit: user.profile?.preferred_unit || "sqft",
      city: user.profile?.city || "Bengaluru",
      state: user.profile?.state || "Karnataka",
      country: user.profile?.country || "India",
    });
  }, [user]);

  if (!loading && !user) {
    return (
      <AppShell title="Settings & Profile">
        <AuthRequiredState moduleName="Settings & Profile" />
      </AppShell>
    );
  }

  const saveProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    setSavedMsg("");
    await apiFetch("/auth/profile", {
      method: "PUT",
      body: JSON.stringify(form),
    });
    await refreshSession();
    setSavedMsg("Profile updated successfully.");
  };

  return (
    <AppShell
      title="Settings, Profile & Integration Status"
      subtitle="Manage user preferences, language defaults & inspect live API vs fallback mode"
    >
      <div className="grid gap-6 lg:grid-cols-12">
        <Card className="p-6 lg:col-span-6">
          <form onSubmit={saveProfile} className="space-y-4 text-xs">
            <h2 className="flex items-center gap-2 text-sm font-bold text-slate-900">
              <UserCheck className="h-4 w-4 text-emerald-600" />
              Account & Regional Defaults
            </h2>
            <div>
              <label className="font-semibold text-slate-700">Full Name</label>
              <input value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2" />
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="font-semibold text-slate-700">Phone</label>
                <input value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2" />
              </div>
              <div>
                <label className="font-semibold text-slate-700">Preferred Language</label>
                <select value={form.preferred_language} onChange={(e) => setForm({ ...form, preferred_language: e.target.value })} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2">
                  <option value="en">English</option>
                  <option value="kn">ಕನ್ನಡ (Kannada)</option>
                  <option value="hi">हिन्दी (Hindi)</option>
                </select>
              </div>
              <div>
                <label className="font-semibold text-slate-700">Measurement Unit</label>
                <select value={form.preferred_unit} onChange={(e) => setForm({ ...form, preferred_unit: e.target.value })} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2">
                  <option value="sqft">Square Feet (sq ft)</option>
                  <option value="sqyd">Square Yards (sq yd)</option>
                  <option value="sqm">Square Metres (sq m)</option>
                </select>
              </div>
              <div>
                <label className="font-semibold text-slate-700">Default City</label>
                <input value={form.city} onChange={(e) => setForm({ ...form, city: e.target.value })} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2" />
              </div>
            </div>
            {savedMsg && (
              <div className="flex items-center gap-1.5 rounded-xl bg-emerald-50 px-3 py-2 text-emerald-800 font-semibold">
                <CheckCircle2 className="h-4 w-4" /> {savedMsg}
              </div>
            )}
            <button type="submit" className="inline-flex items-center gap-2 rounded-xl bg-navy-900 px-5 py-2.5 font-bold text-white">
              <Save className="h-4 w-4" /> Save Preferences
            </button>
          </form>
        </Card>

        <Card className="p-6 lg:col-span-6 space-y-4 text-xs">
          <h2 className="flex items-center gap-2 text-sm font-bold text-slate-900">
            <Cpu className="h-4 w-4 text-sky-600" />
            Platform Integration & Runtime Status
          </h2>
          {sys && (
            <div className="space-y-3">
              <div className="flex justify-between rounded-xl bg-slate-50 p-3">
                <span className="font-semibold">Database Backend</span>
                <Badge tone="blue">{sys.database_backend}</Badge>
              </div>
              {Object.entries(sys.integrations || {}).map(([k, active]: [string, any]) => (
                <div key={k} className="flex items-center justify-between rounded-xl border border-slate-200 px-3.5 py-2.5">
                  <span className="font-medium capitalize">{k.replace(/_/g, " ")}</span>
                  <Badge tone={active ? "emerald" : "amber"}>
                    {active ? "Active" : "Demo / Fallback Mode"}
                  </Badge>
                </div>
              ))}
              <p className="rounded-xl bg-amber-50 p-3 text-[11px] text-amber-900">
                {sys.disclaimer}
              </p>
            </div>
          )}
        </Card>
      </div>
    </AppShell>
  );
}
