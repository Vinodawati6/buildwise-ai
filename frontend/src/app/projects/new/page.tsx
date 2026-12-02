"use client";

import React, { useState } from "react";
import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { zodResolver } from "@hookform/resolvers/zod";
import { CheckCircle2, ChevronLeft, ChevronRight, Plus, Trash2 } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { AuthRequiredState, Card } from "@/components/ui";
import { useAuthProject } from "@/context/AuthProjectContext";
import { apiFetch } from "@/lib/api";

const ProjectSchema = z.object({
  project_name: z.string().min(2, "Project name is required"),
  owner_full_name: z.string().min(2, "Full name is required"),
  project_type: z.string(),
  country: z.string().min(2),
  state: z.string().min(2),
  district: z.string().min(2),
  city: z.string().min(2),
  address: z.string(),
  latitude: z.coerce.number(),
  longitude: z.coerce.number(),
  occupant_count: z.coerce.number().min(1),
  floors: z.coerce.number().min(1).max(30),
  ownership_status: z.string(),
  dimension_unit: z.enum(["sqft", "sqyd", "sqm"]),
  width_ft: z.coerce.number().positive(),
  length_ft: z.coerce.number().positive(),
  road_access: z.string(),
  plot_orientation: z.string(),
  available_budget: z.coerce.number().nonnegative(),
  current_savings: z.coerce.number().nonnegative(),
  monthly_income: z.coerce.number().nonnegative(),
  monthly_savings_capacity: z.coerce.number().nonnegative(),
  existing_loans: z.coerce.number().nonnegative(),
  expected_start_date: z.string(),
  expected_completion_date: z.string(),
  architectural_style: z.string(),
  bedrooms: z.coerce.number().min(0),
  bathrooms: z.coerce.number().min(1),
  kitchens: z.coerce.number().min(0),
  balconies: z.coerce.number().min(0),
  parking_slots: z.coerce.number().min(0),
  special_requirements: z.string(),
});

type ProjectFormValues = z.infer<typeof ProjectSchema>;

export default function NewProjectWizardPage() {
  const router = useRouter();
  const { user, loading, refreshSession, setActiveProjectId } = useAuthProject();
  const [step, setStep] = useState(1);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [familyMembers, setFamilyMembers] = useState<
    Array<{ name: string; relationship_role: string; age: number; accessibility_needs: string }>
  >([
    { name: "Primary Owner", relationship_role: "Self", age: 35, accessibility_needs: "" },
  ]);

  const {
    register,
    handleSubmit,
    watch,
    formState: { errors },
  } = useForm<ProjectFormValues>({
    resolver: zodResolver(ProjectSchema),
    defaultValues: {
      project_name: "My Dream Residence",
      owner_full_name: user?.full_name || "Aarav Sharma",
      project_type: "Home",
      country: "India",
      state: "Karnataka",
      district: "Bengaluru Urban",
      city: "Bengaluru",
      address: "HSR Layout, Bengaluru",
      latitude: 12.9121,
      longitude: 77.6446,
      occupant_count: 4,
      floors: 2,
      ownership_status: "Owned",
      dimension_unit: "sqft",
      width_ft: 30,
      length_ft: 40,
      road_access: "30 ft Municipal Road",
      plot_orientation: "East",
      available_budget: 4000000,
      current_savings: 1400000,
      monthly_income: 130000,
      monthly_savings_capacity: 50000,
      existing_loans: 0,
      expected_start_date: new Date(Date.now() + 14 * 86400000).toISOString().slice(0, 10),
      expected_completion_date: new Date(Date.now() + 365 * 86400000).toISOString().slice(0, 10),
      architectural_style: "Modern",
      bedrooms: 3,
      bathrooms: 3,
      kitchens: 1,
      balconies: 2,
      parking_slots: 1,
      special_requirements: "Rainwater harvesting, home office corner, solar readiness",
    },
  });

  if (!loading && !user) {
    return (
      <AppShell title="Create Project" subtitle="Smart Onboarding Wizard">
        <AuthRequiredState moduleName="Project Creation Wizard" />
      </AppShell>
    );
  }

  const unit = watch("dimension_unit");
  const wVal = Number(watch("width_ft") || 0);
  const lVal = Number(watch("length_ft") || 0);
  const rawArea = wVal * lVal;
  const sqftPreview =
    unit === "sqm" ? rawArea * 10.7639 : unit === "sqyd" ? rawArea * 9 : rawArea;

  const onSubmit = async (vals: ProjectFormValues, saveAsDraft = false) => {
    setError("");
    setSubmitting(true);
    try {
      const payload = {
        project_name: vals.project_name,
        owner_full_name: vals.owner_full_name,
        project_type: vals.project_type,
        status: saveAsDraft ? "draft" : "planning",
        country: vals.country,
        state: vals.state,
        district: vals.district,
        city: vals.city,
        address: vals.address,
        latitude: vals.latitude,
        longitude: vals.longitude,
        occupant_count: vals.occupant_count,
        floors: vals.floors,
        available_budget: vals.available_budget,
        current_savings: vals.current_savings,
        monthly_income: vals.monthly_income,
        monthly_savings_capacity: vals.monthly_savings_capacity,
        existing_loans: vals.existing_loans,
        expected_start_date: vals.expected_start_date || null,
        expected_completion_date: vals.expected_completion_date || null,
        architectural_style: vals.architectural_style,
        special_requirements: vals.special_requirements,
        is_industrial: ["Industrial", "Warehouse"].includes(vals.project_type),
        family_members: familyMembers.map((fm) => ({
          ...fm,
          room_preference: "",
        })),
        land_property: {
          ownership_status: vals.ownership_status,
          dimension_unit: vals.dimension_unit,
          width_ft: vals.width_ft,
          length_ft: vals.length_ft,
          road_access: vals.road_access,
          plot_orientation: vals.plot_orientation,
          corner_plot: false,
        },
        building_requirement: {
          bedrooms: vals.bedrooms,
          bathrooms: vals.bathrooms,
          kitchens: vals.kitchens,
          balconies: vals.balconies,
          parking_slots: vals.parking_slots,
          preferred_orientation: vals.plot_orientation,
        },
      };

      const created = await apiFetch<{ id: number }>("/projects", {
        method: "POST",
        body: JSON.stringify(payload),
      });
      await refreshSession();
      setActiveProjectId(created.id);
      router.push("/dashboard");
    } catch (err: any) {
      setError(err.message || "Failed to create project.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <AppShell
      title="Smart Project Onboarding Wizard"
      subtitle="Provide your location, land dimensions, family profile, budget, and architectural preferences"
    >
      <div className="mx-auto max-w-4xl space-y-6">
        {/* Progress Steps */}
        <div className="grid grid-cols-4 gap-2">
          {["1. Identity & Location", "2. Land & Family", "3. Budget & Finance", "4. Design Specs"].map(
            (label, idx) => (
              <button
                key={label}
                type="button"
                onClick={() => setStep(idx + 1)}
                className={`rounded-xl px-3 py-2.5 text-xs font-semibold transition ${
                  step === idx + 1
                    ? "bg-navy-900 text-white"
                    : step > idx + 1
                    ? "bg-emerald-100 text-emerald-800"
                    : "bg-white border border-slate-200 text-slate-500"
                }`}
              >
                {label}
              </button>
            )
          )}
        </div>

        <Card className="p-6 sm:p-8">
          <form onSubmit={handleSubmit((vals) => onSubmit(vals, false))} className="space-y-6">
            {step === 1 && (
              <div className="grid gap-4 sm:grid-cols-2">
                <div>
                  <label className="text-xs font-semibold text-slate-700">Full Name</label>
                  <input {...register("owner_full_name")} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
                  {errors.owner_full_name && <p className="mt-1 text-xs text-rose-600">{errors.owner_full_name.message}</p>}
                </div>
                <div>
                  <label className="text-xs font-semibold text-slate-700">Project Name</label>
                  <input {...register("project_name")} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
                </div>
                <div>
                  <label className="text-xs font-semibold text-slate-700">Project Type</label>
                  <select {...register("project_type")} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm">
                    <option value="Home">Individual House</option>
                    <option value="Apartment">Apartments / Residential Building</option>
                    <option value="Villa">Villa / Luxury Home</option>
                    <option value="Commercial">Commercial Building</option>
                    <option value="Industrial">Industrial Factory</option>
                    <option value="Warehouse">Warehouse / Manufacturing Facility</option>
                    <option value="Renovation">Renovation & Interior Design</option>
                  </select>
                </div>
                <div>
                  <label className="text-xs font-semibold text-slate-700">Country</label>
                  <input {...register("country")} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
                </div>
                <div>
                  <label className="text-xs font-semibold text-slate-700">State</label>
                  <input {...register("state")} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
                </div>
                <div>
                  <label className="text-xs font-semibold text-slate-700">District</label>
                  <input {...register("district")} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
                </div>
                <div>
                  <label className="text-xs font-semibold text-slate-700">City</label>
                  <input {...register("city")} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
                </div>
                <div>
                  <label className="text-xs font-semibold text-slate-700">Address / Locality</label>
                  <input {...register("address")} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
                </div>
                <div>
                  <label className="text-xs font-semibold text-slate-700">GPS Latitude</label>
                  <input type="number" step="0.0001" {...register("latitude")} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
                </div>
                <div>
                  <label className="text-xs font-semibold text-slate-700">GPS Longitude</label>
                  <input type="number" step="0.0001" {...register("longitude")} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
                </div>
              </div>
            )}

            {step === 2 && (
              <div className="space-y-6">
                <div className="grid gap-4 sm:grid-cols-3">
                  <div>
                    <label className="text-xs font-semibold text-slate-700">Land Ownership</label>
                    <select {...register("ownership_status")} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm">
                      <option>Owned</option>
                      <option>Looking to buy</option>
                      <option>Renting</option>
                    </select>
                  </div>
                  <div>
                    <label className="text-xs font-semibold text-slate-700">Dimension Unit</label>
                    <select {...register("dimension_unit")} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm">
                      <option value="sqft">Square Feet (ft)</option>
                      <option value="sqyd">Square Yards (yd)</option>
                      <option value="sqm">Square Metres (m)</option>
                    </select>
                  </div>
                  <div>
                    <label className="text-xs font-semibold text-slate-700">Plot Orientation</label>
                    <select {...register("plot_orientation")} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm">
                      <option>East</option>
                      <option>North</option>
                      <option>West</option>
                      <option>South</option>
                      <option>Northeast</option>
                    </select>
                  </div>
                  <div>
                    <label className="text-xs font-semibold text-slate-700">Plot Width</label>
                    <input type="number" step="0.1" {...register("width_ft")} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
                  </div>
                  <div>
                    <label className="text-xs font-semibold text-slate-700">Plot Length</label>
                    <input type="number" step="0.1" {...register("length_ft")} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
                  </div>
                  <div>
                    <label className="text-xs font-semibold text-slate-700">Road Access</label>
                    <input {...register("road_access")} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
                  </div>
                </div>

                <div className="rounded-xl bg-emerald-50 px-4 py-3 text-xs text-emerald-900">
                  Converted Plot Area: <strong>{sqftPreview.toFixed(0)} sq ft</strong> |{" "}
                  <strong>{(sqftPreview / 9).toFixed(1)} sq yd</strong> |{" "}
                  <strong>{(sqftPreview * 0.092903).toFixed(1)} sq m</strong>
                </div>

                <div className="grid gap-4 sm:grid-cols-2">
                  <div>
                    <label className="text-xs font-semibold text-slate-700">Expected Occupants / Family Members</label>
                    <input type="number" {...register("occupant_count")} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
                  </div>
                  <div>
                    <label className="text-xs font-semibold text-slate-700">Number of Floors</label>
                    <input type="number" {...register("floors")} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
                  </div>
                </div>

                <div>
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-bold text-slate-700">Family / Occupant Profiles</span>
                    <button
                      type="button"
                      onClick={() =>
                        setFamilyMembers([
                          ...familyMembers,
                          { name: "", relationship_role: "Child", age: 12, accessibility_needs: "" },
                        ])
                      }
                      className="inline-flex items-center gap-1 text-xs font-semibold text-emerald-700"
                    >
                      <Plus className="h-3.5 w-3.5" /> Add Member
                    </button>
                  </div>
                  <div className="mt-2 space-y-2">
                    {familyMembers.map((fm, i) => (
                      <div key={i} className="grid grid-cols-12 gap-2">
                        <input
                          placeholder="Name"
                          value={fm.name}
                          onChange={(e) => {
                            const copy = [...familyMembers];
                            copy[i].name = e.target.value;
                            setFamilyMembers(copy);
                          }}
                          className="col-span-4 rounded-lg border border-slate-300 px-2.5 py-1.5 text-xs"
                        />
                        <input
                          placeholder="Role"
                          value={fm.relationship_role}
                          onChange={(e) => {
                            const copy = [...familyMembers];
                            copy[i].relationship_role = e.target.value;
                            setFamilyMembers(copy);
                          }}
                          className="col-span-3 rounded-lg border border-slate-300 px-2.5 py-1.5 text-xs"
                        />
                        <input
                          type="number"
                          placeholder="Age"
                          value={fm.age}
                          onChange={(e) => {
                            const copy = [...familyMembers];
                            copy[i].age = Number(e.target.value);
                            setFamilyMembers(copy);
                          }}
                          className="col-span-2 rounded-lg border border-slate-300 px-2.5 py-1.5 text-xs"
                        />
                        <input
                          placeholder="Accessibility notes"
                          value={fm.accessibility_needs}
                          onChange={(e) => {
                            const copy = [...familyMembers];
                            copy[i].accessibility_needs = e.target.value;
                            setFamilyMembers(copy);
                          }}
                          className="col-span-2 rounded-lg border border-slate-300 px-2.5 py-1.5 text-xs"
                        />
                        <button
                          type="button"
                          onClick={() => setFamilyMembers(familyMembers.filter((_, idx) => idx !== i))}
                          className="col-span-1 flex items-center justify-center text-rose-500"
                        >
                          <Trash2 className="h-4 w-4" />
                        </button>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            )}

            {step === 3 && (
              <div className="grid gap-4 sm:grid-cols-2">
                <div>
                  <label className="text-xs font-semibold text-slate-700">Available Total Budget (INR)</label>
                  <input type="number" {...register("available_budget")} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
                </div>
                <div>
                  <label className="text-xs font-semibold text-slate-700">Current Savings (INR)</label>
                  <input type="number" {...register("current_savings")} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
                </div>
                <div>
                  <label className="text-xs font-semibold text-slate-700">Monthly Household Income (INR)</label>
                  <input type="number" {...register("monthly_income")} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
                </div>
                <div>
                  <label className="text-xs font-semibold text-slate-700">Monthly Construction Savings Capacity (INR)</label>
                  <input type="number" {...register("monthly_savings_capacity")} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
                </div>
                <div>
                  <label className="text-xs font-semibold text-slate-700">Existing Loans EMI / Commitments (INR/mo)</label>
                  <input type="number" {...register("existing_loans")} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
                </div>
                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className="text-xs font-semibold text-slate-700">Expected Start</label>
                    <input type="date" {...register("expected_start_date")} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
                  </div>
                  <div>
                    <label className="text-xs font-semibold text-slate-700">Expected Completion</label>
                    <input type="date" {...register("expected_completion_date")} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
                  </div>
                </div>
              </div>
            )}

            {step === 4 && (
              <div className="space-y-4">
                <div className="grid gap-4 sm:grid-cols-3">
                  <div>
                    <label className="text-xs font-semibold text-slate-700">Architectural Style</label>
                    <select {...register("architectural_style")} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm">
                      <option>Modern</option>
                      <option>Contemporary</option>
                      <option>Minimalist</option>
                      <option>Traditional</option>
                      <option>Luxury</option>
                    </select>
                  </div>
                  <div>
                    <label className="text-xs font-semibold text-slate-700">Bedrooms</label>
                    <input type="number" {...register("bedrooms")} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
                  </div>
                  <div>
                    <label className="text-xs font-semibold text-slate-700">Bathrooms</label>
                    <input type="number" {...register("bathrooms")} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
                  </div>
                  <div>
                    <label className="text-xs font-semibold text-slate-700">Kitchens</label>
                    <input type="number" {...register("kitchens")} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
                  </div>
                  <div>
                    <label className="text-xs font-semibold text-slate-700">Balconies</label>
                    <input type="number" {...register("balconies")} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
                  </div>
                  <div>
                    <label className="text-xs font-semibold text-slate-700">Parking Slots</label>
                    <input type="number" {...register("parking_slots")} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
                  </div>
                </div>
                <div>
                  <label className="text-xs font-semibold text-slate-700">Special Requirements</label>
                  <textarea rows={3} {...register("special_requirements")} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
                </div>
              </div>
            )}

            {error && (
              <div className="rounded-xl bg-rose-50 px-4 py-2.5 text-xs font-medium text-rose-700">
                {error}
              </div>
            )}

            <div className="flex flex-wrap items-center justify-between gap-3 border-t border-slate-200 pt-4">
              <div className="flex gap-2">
                {step > 1 && (
                  <button
                    type="button"
                    onClick={() => setStep(step - 1)}
                    className="inline-flex items-center gap-1 rounded-xl border border-slate-300 px-4 py-2 text-xs font-semibold text-slate-700"
                  >
                    <ChevronLeft className="h-4 w-4" /> Previous
                  </button>
                )}
                <button
                  type="button"
                  disabled={submitting}
                  onClick={handleSubmit((vals) => onSubmit(vals, true))}
                  className="rounded-xl border border-slate-300 px-4 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50"
                >
                  Save Draft & Continue Later
                </button>
              </div>

              {step < 4 ? (
                <button
                  type="button"
                  onClick={() => setStep(step + 1)}
                  className="inline-flex items-center gap-1 rounded-xl bg-navy-900 px-5 py-2.5 text-xs font-semibold text-white"
                >
                  Next Step <ChevronRight className="h-4 w-4" />
                </button>
              ) : (
                <button
                  type="submit"
                  disabled={submitting}
                  className="inline-flex items-center gap-2 rounded-xl bg-emerald-500 px-6 py-2.5 text-xs font-bold text-navy-950 hover:bg-emerald-400"
                >
                  <CheckCircle2 className="h-4 w-4" />
                  {submitting ? "Creating Project..." : "Create Project & Open Dashboard"}
                </button>
              )}
            </div>
          </form>
        </Card>
      </div>
    </AppShell>
  );
}
