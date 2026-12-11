import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "ChronoGraph — Temporal GraphRAG",
  description: "Enterprise forensics over engineering history using temporal knowledge graphs",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
