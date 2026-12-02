import { Recorded } from "@/features/showcase/recorded";
import { showcase } from "@/lib/evidence/mode";
import { Suspense } from "react";
import { SpatialWorkspace } from "@/features/spatial/workspace";

export default function Page() {
  if (showcase) return <Recorded page="spatial" />;
  return (
    <Suspense fallback={<p>Loading spatial workspace…</p>}>
      <SpatialWorkspace />
    </Suspense>
  );
}
