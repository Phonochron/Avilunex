import { Suspense } from "react";
import { SpatialWorkspace } from "@/features/spatial/workspace";

export default function Page() {
  return (
    <Suspense fallback={<p>Loading spatial workspace…</p>}>
      <SpatialWorkspace />
    </Suspense>
  );
}
