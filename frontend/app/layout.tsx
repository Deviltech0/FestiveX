import type { Metadata, Viewport } from "next";
import Link from "next/link";
import AccessibleModeToggle from "@/components/AccessibleModeToggle";
import NavLinks from "@/components/NavLinks";
import { ToastProvider } from "@/components/Toast";
import "./globals.css";

export const metadata: Metadata = {
  title: "FestiveX — AI-Powered Festival Scheduling",
  description: "Schedule. Detect. Resolve. Optimize. AI-powered multi-sport festival scheduling for college campuses.",
  manifest: "/manifest.webmanifest",
};

export const viewport: Viewport = {
  themeColor: "#7c3aed",
  width: "device-width",
  initialScale: 1,
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <a href="#main" className="skip-link">
          Skip to main content
        </a>
        <nav className="nav" aria-label="Primary">
          <Link href="/" className="brand" aria-label="FestiveX home">
            <span className="brand-dot" aria-hidden />
            FestiveX
          </Link>
          <span className="tagline" aria-hidden>
            Schedule · Detect · Resolve · Optimize
          </span>
          <div className="spacer" />
          <NavLinks />
          <AccessibleModeToggle />
        </nav>
        <ToastProvider>
          <div id="main">{children}</div>
        </ToastProvider>
      </body>
    </html>
  );
}
