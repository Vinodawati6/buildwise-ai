import type { Metadata } from "next";
import { Plus_Jakarta_Sans } from "next/font/google";
import "./globals.css";
import { AuthProjectProvider } from "@/context/AuthProjectContext";

const jakarta = Plus_Jakarta_Sans({
  subsets: ["latin"],
  weight: ["400", "500", "600", "700", "800"],
});

export const metadata: Metadata = {
  title: "BuildWise AI — Intelligent Home & Industrial Construction Planner",
  description:
    "From Your Dream to Your Blueprint. From Your Budget to Your Building. AI-powered architecture, cost estimation, Vastu & Panchanga, GIS location intelligence, and construction project management.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className={jakarta.className}>
        <AuthProjectProvider>{children}</AuthProjectProvider>
      </body>
    </html>
  );
}
