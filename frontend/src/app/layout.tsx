import type { Metadata } from "next";
import type { ReactNode } from "react";
import "@fontsource-variable/inter";
import "./globals.css";
import { Theme } from "@/providers/theme";
import { showcase } from "@/lib/evidence/mode";

export const metadata: Metadata = {
  title: "Avilunex — Poultry Intelligence",
  description: "Inspect visible flock patterns with image and video analysis.",
  ...(showcase ? {} : { icons: { icon: "/brand/mark.png" } }),
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body>
        <div className="ambient" aria-hidden="true">
          <span />
        </div>
        <Theme>{children}</Theme>
      </body>
    </html>
  );
}
