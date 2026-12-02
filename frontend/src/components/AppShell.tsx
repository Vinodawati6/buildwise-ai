"use client";

import React, { useState } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import {
  Bot,
  Building2,
  Calculator,
  Compass,
  Factory,
  FileSpreadsheet,
  FolderPlus,
  Home,
  LayoutDashboard,
  LogOut,
  MapPin,
  Menu,
  PencilRuler,
  Search,
  Settings,
  Sun,
  Wallet,
  X,
} from "lucide-react";
import { useAuthProject } from "@/context/AuthProjectContext";

const NAV_ITEMS = [
  { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { href: "/projects/new", label: "Create Project", icon: FolderPlus },
  { href: "/design-studio", label: "AI Design Studio", icon: PencilRuler },
  { href: "/vastu-panchanga", label: "Vastu & Panchanga", icon: Sun },
  { href: "/location", label: "Location Intelligence", icon: MapPin },
  { href: "/cost-estimator", label: "Cost Estimator", icon: Calculator },
  { href: "/financial-planner", label: "Financial Planner", icon: Wallet },
  { href: "/properties", label: "Properties & Comparison", icon: Search },
  { href: "/industrial", label: "Industrial Planner", icon: Factory },
  { href: "/project-manager", label: "Project Manager", icon: Building2 },
  { href: "/assistant", label: "AI Architect", icon: Bot },
  { href: "/reports", label: "Reports & Exports", icon: FileSpreadsheet },
  { href: "/settings", label: "Settings & Profile", icon: Settings },
];

export function AppShell({
  title,
  subtitle,
  children,
}: {
  title: string;
  subtitle?: string;
  children: React.ReactNode;
}) {
  const pathname = usePathname();
  const router = useRouter();
  const { user, projects, activeProject, setActiveProjectId, logout } =
    useAuthProject();
  const [mobileOpen, setMobileOpen] = useState(false);

  const SidebarContent = () => (
    <div className="flex h-full flex-col bg-navy-900 text-slate-200">
      <div className="flex items-center justify-between border-b border-white/10 px-5 py-4">
        <Link href="/" className="flex items-center gap-2.5">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-emerald-400 to-sky-500 text-navy-950 font-black">
            <Compass className="h-5 w-5" />
          </div>
          <div>
            <div className="text-sm font-bold tracking-tight text-white">
              BuildWise AI
            </div>
            <div className="text-[10px] uppercase tracking-wider text-emerald-400">
              Construction OS
            </div>
          </div>
        </Link>
        <button
          onClick={() => setMobileOpen(false)}
          className="lg:hidden rounded-lg p-1 text-slate-400 hover:text-white"
        >
          <X className="h-5 w-5" />
        </button>
      </div>

      {projects.length > 0 && (
        <div className="border-b border-white/10 px-4 py-3">
          <label className="mb-1 block text-[10px] font-semibold uppercase tracking-wider text-slate-400">
            Active Project
          </label>
          <select
            value={activeProject?.id || ""}
            onChange={(e) => setActiveProjectId(Number(e.target.value))}
            className="w-full rounded-xl border border-white/15 bg-navy-800 px-3 py-2 text-xs font-medium text-white outline-none focus:border-emerald-400"
          >
            {projects.map((p) => (
              <option key={p.id} value={p.id}>
                {p.project_name} ({p.city})
              </option>
            ))}
          </select>
        </div>
      )}

      <nav className="flex-1 space-y-1 overflow-y-auto px-3 py-3">
        {NAV_ITEMS.map((item) => {
          const Icon = item.icon;
          const active = pathname === item.href;
          return (
            <Link
              key={item.href}
              href={item.href}
              onClick={() => setMobileOpen(false)}
              className={`flex items-center gap-3 rounded-xl px-3 py-2.5 text-xs font-medium transition ${
                active
                  ? "bg-emerald-500/15 text-emerald-300 border border-emerald-400/30"
                  : "text-slate-300 hover:bg-white/5 hover:text-white"
              }`}
            >
              <Icon className="h-4 w-4 shrink-0" />
              <span>{item.label}</span>
            </Link>
          );
        })}
      </nav>

      <div className="border-t border-white/10 p-4">
        {user ? (
          <div className="flex items-center justify-between gap-2">
            <div className="min-w-0">
              <div className="truncate text-xs font-semibold text-white">
                {user.full_name}
              </div>
              <div className="truncate text-[11px] text-slate-400">
                {user.email}
              </div>
            </div>
            <button
              onClick={() => {
                logout();
                router.push("/auth");
              }}
              title="Sign Out"
              className="rounded-lg p-2 text-slate-400 hover:bg-white/10 hover:text-white transition"
            >
              <LogOut className="h-4 w-4" />
            </button>
          </div>
        ) : (
          <Link
            href="/auth"
            className="block w-full rounded-xl bg-emerald-500 py-2 text-center text-xs font-semibold text-navy-950 hover:bg-emerald-400 transition"
          >
            Sign In / Register
          </Link>
        )}
      </div>
    </div>
  );

  return (
    <div className="flex min-h-screen bg-slate-50">
      <aside className="hidden w-64 shrink-0 lg:block">
        <div className="sticky top-0 h-screen">
          <SidebarContent />
        </div>
      </aside>

      {mobileOpen && (
        <div className="fixed inset-0 z-50 flex lg:hidden">
          <div className="w-68 max-w-xs h-full">
            <SidebarContent />
          </div>
          <div
            className="flex-1 bg-black/50"
            onClick={() => setMobileOpen(false)}
          />
        </div>
      )}

      <div className="flex min-w-0 flex-1 flex-col">
        <header className="sticky top-0 z-30 border-b border-slate-200 bg-white/90 backdrop-blur px-4 py-3.5 sm:px-6">
          <div className="flex items-center justify-between gap-4">
            <div className="flex items-center gap-3">
              <button
                onClick={() => setMobileOpen(true)}
                className="lg:hidden rounded-lg border border-slate-200 p-2 text-slate-700"
              >
                <Menu className="h-5 w-5" />
              </button>
              <div>
                <h1 className="text-lg font-bold text-slate-900 sm:text-xl">
                  {title}
                </h1>
                {subtitle && (
                  <p className="text-xs text-slate-500">{subtitle}</p>
                )}
              </div>
            </div>
            <div className="flex items-center gap-2">
              <Link
                href="/"
                className="hidden sm:inline-flex items-center gap-1.5 rounded-xl border border-slate-200 px-3 py-1.5 text-xs font-medium text-slate-600 hover:bg-slate-100"
              >
                <Home className="h-3.5 w-3.5" />
                Landing
              </Link>
              <Link
                href="/assistant"
                className="inline-flex items-center gap-1.5 rounded-xl bg-navy-900 px-3.5 py-1.5 text-xs font-semibold text-white hover:bg-navy-800 transition"
              >
                <Bot className="h-3.5 w-3.5 text-emerald-400" />
                Ask AI Architect
              </Link>
            </div>
          </div>
        </header>

        <main className="flex-1 p-4 sm:p-6 max-w-7xl w-full mx-auto">
          {children}
        </main>
      </div>
    </div>
  );
}
