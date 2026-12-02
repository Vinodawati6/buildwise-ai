import type { MetadataRoute } from "next";

export default function sitemap(): MetadataRoute.Sitemap {
  const baseUrl =
    process.env.NEXT_PUBLIC_SITE_URL || "https://buildwise-ai.vercel.app";
  const routes = [
    "",
    "/auth",
    "/dashboard",
    "/design-studio",
    "/vastu-panchanga",
    "/location",
    "/cost-estimator",
    "/financial-planner",
    "/properties",
    "/industrial",
    "/project-manager",
    "/assistant",
    "/reports",
  ];
  return routes.map((route) => ({
    url: `${baseUrl}${route}`,
    lastModified: new Date(),
    changeFrequency: "weekly",
    priority: route === "" ? 1.0 : 0.8,
  }));
}
