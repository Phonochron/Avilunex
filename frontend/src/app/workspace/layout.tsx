import type { ReactNode } from "react";
import { Shell } from "@/components/layout/shell";
import { DemoGate } from "@/features/demo-access/gate";

export default function Layout({ children }: { children: ReactNode }) {
  return <Shell><DemoGate>{children}</DemoGate></Shell>;
}
