import type { Metadata } from "next";
import "./globals.css";
export const metadata: Metadata = { title: "TracePilot — AI Observability", description: "Monitor, inspect, and evaluate your LLM applications." };
export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body>{children}</body></html>;
}
