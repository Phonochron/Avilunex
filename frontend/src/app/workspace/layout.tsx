import type { ReactNode } from "react";
import { Shell } from "@/components/layout/shell";
import { DemoGate } from "@/features/demo-access/gate";
import { showcase } from "@/lib/evidence/mode";

export default function Layout({ children }: { children: ReactNode }) {
  return <Shell>{showcase ? children : <DemoGate>{children}</DemoGate>}</Shell>;
}
