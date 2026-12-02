import { Recorded } from "@/features/showcase/recorded";
import { showcase } from "@/lib/evidence/mode";
import { Suspense } from "react";
import { ImageWorkspace } from "@/features/image/workspace";

export default function Page() {
  if (showcase) return <Recorded page="image" />;
  return (
    <Suspense fallback={<p>Loading image workspace…</p>}>
      <ImageWorkspace />
    </Suspense>
  );
}
