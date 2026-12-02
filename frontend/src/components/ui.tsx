"use client";

import React from "react";
import Link from "next/link";
import { AlertTriangle, Lock } from "lucide-react";

export function Card({
  children,
  className = "",
}: {
  children: React.ReactNode;
  className?: string;
}) {
  return (
    <div
      className={`rounded-2xl border border-slate-200 bg-white shadow-sm ${className}`}
    >
      {children}
    </div>
  );
}

export function Badge({
  children,
  tone = "slate",
}: {
  children: React.ReactNode;
  tone?: "slate" | "emerald" | "blue" | "amber" | "rose";
}) {
  const tones = {
    slate: "bg-slate-100 text-slate-700 border-slate-200",
    emerald: "bg-emerald-50 text-emerald-700 border-emerald-200",
    blue: "bg-blue-50 text-blue-700 border-blue-200",
    amber: "bg-amber-50 text-amber-800 border-amber-200",
    rose: "bg-rose-50 text-rose-700 border-rose-200",
  };
  return (
    <span
      className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-medium ${tones[tone]}`}
    >
      {children}
    </span>
  );
}

export function DisclaimerBanner({ text }: { text: string }) {
  return (
    <div className="flex items-start gap-2.5 rounded-xl border border-amber-200 bg-amber-50/80 px-4 py-3 text-xs text-amber-900">
      <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-amber-600" />
      <span>{text}</span>
    </div>
  );
}

export function AuthRequiredState({ moduleName }: { moduleName: string }) {
  return (
    <Card className="mx-auto my-12 max-w-lg p-8 text-center">
      <div className="mx-auto mb-4 flex h-12 w-12 items-center justify-center rounded-2xl bg-navy-900 text-emerald-400">
        <Lock className="h-6 w-6" />
      </div>
      <h2 className="text-xl font-bold text-slate-900">
        Sign in to open {moduleName}
      </h2>
      <p className="mt-2 text-sm text-slate-600">
        Your projects, designs, cost estimates, and financial plans are securely stored in your account. Use your account or try the instant Demo Workspace.
      </p>
      <div className="mt-6 flex justify-center gap-3">
        <Link
          href="/auth"
          className="rounded-xl bg-navy-900 px-5 py-2.5 text-sm font-semibold text-white hover:bg-navy-800 transition"
        >
          Sign In / Demo Access
        </Link>
        <Link
          href="/"
          className="rounded-xl border border-slate-300 px-5 py-2.5 text-sm font-semibold text-slate-700 hover:bg-slate-50 transition"
        >
          Back Home
        </Link>
      </div>
    </Card>
  );
}
