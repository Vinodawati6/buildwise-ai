"use client";

import React, { createContext, useContext, useEffect, useState, useCallback } from "react";
import { apiFetch, getStoredToken, setStoredToken } from "@/lib/api";

export interface UserData {
  id: number;
  email: string;
  full_name: string;
  role: string;
  profile: {
    phone: string;
    preferred_language: string;
    preferred_unit: string;
    city: string;
    state: string;
    country: string;
    notifications_enabled: boolean;
  };
}

export interface ProjectSummary {
  id: number;
  project_name: string;
  owner_full_name: string;
  project_type: string;
  status: string;
  country: string;
  state: string;
  district: string;
  city: string;
  address: string;
  occupant_count: number;
  floors: number;
  available_budget: number;
  current_savings: number;
  monthly_income: number;
  monthly_savings_capacity: number;
  existing_loans: number;
  expected_start_date: string | null;
  expected_completion_date: string | null;
  architectural_style: string;
  special_requirements: string;
  is_industrial: boolean;
  progress_pct: number;
  total_spent_inr: number;
  land_property?: any;
  location_data?: any;
  building_requirement?: any;
  family_members?: any[];
}

interface AuthProjectContextType {
  user: UserData | null;
  projects: ProjectSummary[];
  activeProject: ProjectSummary | null;
  loading: boolean;
  setActiveProjectId: (id: number) => void;
  refreshSession: () => Promise<void>;
  logout: () => void;
}

const AuthProjectContext = createContext<AuthProjectContextType>({
  user: null,
  projects: [],
  activeProject: null,
  loading: true,
  setActiveProjectId: () => {},
  refreshSession: async () => {},
  logout: () => {},
});

export function AuthProjectProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<UserData | null>(null);
  const [projects, setProjects] = useState<ProjectSummary[]>([]);
  const [activeId, setActiveId] = useState<number | null>(null);
  const [loading, setLoading] = useState(true);

  const refreshSession = useCallback(async () => {
    const token = getStoredToken();
    if (!token) {
      setUser(null);
      setProjects([]);
      setLoading(false);
      return;
    }
    try {
      const me = await apiFetch<UserData>("/auth/me");
      setUser(me);
      const projList = await apiFetch<ProjectSummary[]>("/projects");
      setProjects(projList);
      const savedId = Number(localStorage.getItem("buildwise_active_project_id") || "0");
      if (projList.length > 0) {
        const match = projList.find((p) => p.id === savedId) || projList[0];
        setActiveId(match.id);
      } else {
        setActiveId(null);
      }
    } catch {
      setStoredToken(null);
      setUser(null);
      setProjects([]);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refreshSession();
  }, [refreshSession]);

  const setActiveProjectId = (id: number) => {
    setActiveId(id);
    if (typeof window !== "undefined") {
      localStorage.setItem("buildwise_active_project_id", String(id));
    }
  };

  const logout = () => {
    setStoredToken(null);
    setUser(null);
    setProjects([]);
    setActiveId(null);
  };

  const activeProject = projects.find((p) => p.id === activeId) || projects[0] || null;

  return (
    <AuthProjectContext.Provider
      value={{
        user,
        projects,
        activeProject,
        loading,
        setActiveProjectId,
        refreshSession,
        logout,
      }}
    >
      {children}
    </AuthProjectContext.Provider>
  );
}

export function useAuthProject() {
  return useContext(AuthProjectContext);
}
