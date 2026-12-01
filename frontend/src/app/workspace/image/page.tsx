import { Suspense } from "react";
import { ImageWorkspace } from "@/features/image/workspace";

export default function Page() {
  return (
    <Suspense fallback={<p>Loading image workspace…</p>}>
      <ImageWorkspace />
    </Suspense>
  );
}
