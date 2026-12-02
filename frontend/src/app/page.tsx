"use client";

import React from "react";
import Link from "next/link";
import { motion } from "framer-motion";
import {
  ArrowRight,
  Bot,
  Building2,
  Calculator,
  Compass,
  Factory,
  FileSpreadsheet,
  MapPin,
  PencilRuler,
  Search,
  ShieldAlert,
  Sun,
  Wallet,
} from "lucide-react";

const MODULES = [
  {
    title: "AI Architectural Design Studio",
    desc: "Parametric 2D CAD floor plans, room geometry, elevation concepts, kitchen & bath layouts, and budget variants.",
    href: "/design-studio",
    icon: PencilRuler,
  },
  {
    title: "Live Construction Cost Engine",
    desc: "20-head Indian city BOQ cost breakdown, cement/steel/sand quantities, and low/standard/premium scenarios.",
    href: "/cost-estimator",
    icon: Calculator,
  },
  {
    title: "Vastu Shastra & Panchanga",
    desc: "Directional kitchen & room evaluation plus astronomical Tithi/Nakshatra/Muhurta dates in English, Kannada & Hindi.",
    href: "/vastu-panchanga",
    icon: Sun,
  },
  {
    title: "Google Maps & GIS Intelligence",
    desc: "Interactive plot picker, nearby schools/hospitals/suppliers, and site accessibility reports.",
    href: "/location",
    icon: MapPin,
  },
  {
    title: "Financial & Loan Analyzer",
    desc: "Affordability score, emergency reserves, EMI tenure comparison, and shortfall mitigation plans.",
    href: "/financial-planner",
    icon: Wallet,
  },
  {
    title: "Property & Home vs Flat Engine",
    desc: "Side-by-side property comparison and 5-way Buy Flat vs Plot + Construct vs Phased Build analysis.",
    href: "/properties",
    icon: Search,
  },
  {
    title: "Industrial Construction Planner",
    desc: "Factory, warehouse & logistics zone layouts, kVA/KLD utilities, fire corridors, and PEB cost estimates.",
    href: "/industrial",
    icon: Factory,
  },
  {
    title: "25-Stage Project Manager",
    desc: "Interactive schedule with delay ripple propagation, expense tracking, site diary, and contractor directory.",
    href: "/project-manager",
    icon: Building2,
  },
  {
    title: "BuildWise AI Architect & Reports",
    desc: "Project-aware multilingual RAG assistant plus downloadable PDF, Excel, and CSV executive reports.",
    href: "/assistant",
    icon: Bot,
  },
];

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-white text-slate-900">
      {/* Top Navbar */}
      <header className="sticky top-0 z-40 border-b border-slate-200/80 bg-white/90 backdrop-blur">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3.5 sm:px-6">
          <div className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-navy-900 text-emerald-400">
              <Compass className="h-5 w-5" />
            </div>
            <div>
              <span className="text-base font-extrabold tracking-tight text-navy-900">
                BuildWise AI
              </span>
              <span className="ml-2 hidden rounded-full bg-emerald-50 px-2 py-0.5 text-[11px] font-semibold text-emerald-700 sm:inline">
                Home & Industrial Planner
              </span>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <Link
              href="/dashboard"
              className="text-sm font-medium text-slate-600 hover:text-navy-900"
            >
              Dashboard
            </Link>
            <Link
              href="/auth"
              className="rounded-xl border border-slate-300 px-4 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50 transition"
            >
              Sign In
            </Link>
            <Link
              href="/projects/new"
              className="rounded-xl bg-navy-900 px-4 py-2 text-sm font-semibold text-white hover:bg-navy-800 transition"
            >
              Start Your Project
            </Link>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="relative overflow-hidden bg-navy-900 text-white">
        <div className="arch-grid absolute inset-0 opacity-30" />
        <div className="relative mx-auto max-w-7xl px-4 py-20 sm:px-6 lg:py-24">
          <div className="grid items-center gap-12 lg:grid-cols-12">
            <motion.div
              initial={{ opacity: 0, y: 18 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5 }}
              className="lg:col-span-7"
            >
              <div className="inline-flex items-center gap-2 rounded-full border border-emerald-400/30 bg-emerald-500/10 px-3.5 py-1 text-xs font-semibold text-emerald-300">
                From Your Dream to Your Blueprint. From Your Budget to Your Building.
              </div>
              <h1 className="mt-5 text-4xl font-extrabold tracking-tight text-white sm:text-5xl lg:text-6xl">
                Build Your Dream Home{" "}
                <span className="bg-gradient-to-r from-emerald-400 to-sky-400 bg-clip-text text-transparent">
                  With Intelligence.
                </span>
              </h1>
              <p className="mt-5 max-w-2xl text-base leading-relaxed text-slate-300 sm:text-lg">
                AI-powered architecture, construction cost analysis, Vastu planning, property discovery and complete project management in one platform.
              </p>

              {/* 4 Primary CTAs */}
              <div className="mt-8 flex flex-wrap gap-3">
                <Link
                  href="/projects/new"
                  className="inline-flex items-center gap-2 rounded-xl bg-emerald-500 px-5 py-3 text-sm font-bold text-navy-950 hover:bg-emerald-400 transition shadow-lg shadow-emerald-500/20"
                >
                  Start Your Project
                  <ArrowRight className="h-4 w-4" />
                </Link>
                <Link
                  href="/design-studio"
                  className="inline-flex items-center gap-2 rounded-xl border border-white/20 bg-white/10 px-5 py-3 text-sm font-semibold text-white hover:bg-white/15 transition"
                >
                  <PencilRuler className="h-4 w-4 text-sky-400" />
                  Explore AI Designs
                </Link>
                <Link
                  href="/cost-estimator"
                  className="inline-flex items-center gap-2 rounded-xl border border-white/20 bg-white/10 px-5 py-3 text-sm font-semibold text-white hover:bg-white/15 transition"
                >
                  <Calculator className="h-4 w-4 text-emerald-400" />
                  Calculate Construction Cost
                </Link>
                <Link
                  href="/properties"
                  className="inline-flex items-center gap-2 rounded-xl border border-white/20 bg-white/10 px-5 py-3 text-sm font-semibold text-white hover:bg-white/15 transition"
                >
                  <Search className="h-4 w-4 text-amber-300" />
                  Compare Properties
                </Link>
              </div>
            </motion.div>

            {/* Architectural Glass Preview Card */}
            <motion.div
              initial={{ opacity: 0, scale: 0.96 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ duration: 0.5, delay: 0.1 }}
              className="lg:col-span-5"
            >
              <div className="glass-panel rounded-3xl p-6 shadow-2xl">
                <div className="flex items-center justify-between border-b border-white/10 pb-4">
                  <div>
                    <div className="text-xs font-semibold uppercase tracking-wider text-emerald-400">
                      Live Sample Blueprint
                    </div>
                    <div className="text-lg font-bold text-white">
                      30x40 ft East-Facing Duplex
                    </div>
                  </div>
                  <span className="rounded-lg bg-sky-500/20 px-2.5 py-1 text-xs font-semibold text-sky-300">
                    1,780 sq ft
                  </span>
                </div>
                <div className="mt-4 grid grid-cols-2 gap-3 text-xs">
                  <div className="rounded-xl bg-white/5 p-3">
                    <div className="text-slate-400">Est. Construction</div>
                    <div className="mt-1 text-base font-bold text-white">
                      ₹38.27 Lakh
                    </div>
                    <div className="text-[11px] text-emerald-400">
                      ₹2,150 / sq ft (Bengaluru)
                    </div>
                  </div>
                  <div className="rounded-xl bg-white/5 p-3">
                    <div className="text-slate-400">Vastu Alignment</div>
                    <div className="mt-1 text-base font-bold text-white">
                      92 / 100
                    </div>
                    <div className="text-[11px] text-sky-300">
                      SE Kitchen • NE Pooja
                    </div>
                  </div>
                  <div className="rounded-xl bg-white/5 p-3">
                    <div className="text-slate-400">Core Material Demand</div>
                    <div className="mt-1 font-semibold text-white">
                      748 Cement Bags • 6.85 MT Steel
                    </div>
                  </div>
                  <div className="rounded-xl bg-white/5 p-3">
                    <div className="text-slate-400">Schedule Engine</div>
                    <div className="mt-1 font-semibold text-white">
                      25 Stages • 11.3 Months
                    </div>
                  </div>
                </div>
                <div className="mt-4 flex items-center justify-between rounded-xl bg-emerald-500/15 px-4 py-3 text-xs text-emerald-200">
                  <span>PDF, Excel & CSV Reports Ready</span>
                  <Link
                    href="/auth"
                    className="font-bold text-emerald-300 underline"
                  >
                    Try Demo Workspace →
                  </Link>
                </div>
              </div>
            </motion.div>
          </div>
        </div>
      </section>

      {/* Modules Grid */}
      <section className="mx-auto max-w-7xl px-4 py-16 sm:px-6">
        <div className="max-w-2xl">
          <h2 className="text-2xl font-extrabold text-navy-900 sm:text-3xl">
            Complete Lifecycle Construction Intelligence
          </h2>
          <p className="mt-2 text-sm text-slate-600">
            Every planning, engineering, financial, cultural, and execution module connected to one persistent project database.
          </p>
        </div>

        <div className="mt-10 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {MODULES.map((m) => {
            const Icon = m.icon;
            return (
              <Link
                key={m.title}
                href={m.href}
                className="group rounded-2xl border border-slate-200 bg-white p-6 shadow-sm transition hover:-translate-y-0.5 hover:border-emerald-400 hover:shadow-md"
              >
                <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-navy-900 text-emerald-400 group-hover:bg-emerald-500 group-hover:text-navy-950 transition">
                  <Icon className="h-5 w-5" />
                </div>
                <h3 className="mt-4 text-base font-bold text-slate-900">
                  {m.title}
                </h3>
                <p className="mt-2 text-xs leading-relaxed text-slate-600">
                  {m.desc}
                </p>
                <div className="mt-4 inline-flex items-center gap-1 text-xs font-semibold text-sky-600">
                  Open Module <ArrowRight className="h-3.5 w-3.5" />
                </div>
              </Link>
            );
          })}
        </div>
      </section>

      {/* Engineering Disclaimer Footer */}
      <footer className="border-t border-slate-200 bg-slate-50 py-10">
        <div className="mx-auto max-w-7xl px-4 sm:px-6">
          <div className="flex items-start gap-3 rounded-2xl border border-amber-200 bg-amber-50 p-4 text-xs text-amber-900">
            <ShieldAlert className="mt-0.5 h-5 w-5 shrink-0 text-amber-600" />
            <div>
              <strong>Important Engineering & Cultural Disclaimer:</strong>{" "}
              BuildWise AI is a planning and decision-support platform—not a substitute for licensed architectural, structural, geotechnical, electrical, fire-safety, or legal professionals. AI-generated designs are conceptual only. Vastu Shastra and Panchanga outputs provide traditional cultural guidance and must never compromise structural safety, sanitation, ventilation, fire exits, or municipal building codes (NBC / local bylaws).
            </div>
          </div>
          <div className="mt-6 flex flex-wrap items-center justify-between gap-4 text-xs text-slate-500">
            <span>© 2026 BuildWise AI — Intelligent Home & Industrial Construction Planner</span>
            <div className="flex gap-4">
              <Link href="/reports" className="hover:text-slate-900 flex items-center gap-1">
                <FileSpreadsheet className="h-3.5 w-3.5" /> Reports
              </Link>
              <Link href="/settings" className="hover:text-slate-900">
                System Status
              </Link>
            </div>
          </div>
        </div>
      </footer>
    </div>
  );
}
