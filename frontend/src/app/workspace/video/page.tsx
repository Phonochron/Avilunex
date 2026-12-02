import { Recorded } from "@/features/showcase/recorded";
import { showcase } from "@/lib/evidence/mode";
import { Suspense } from "react";
import { VideoWorkspace } from "@/features/video/workspace";

export default function Page() {
  if (showcase) return <Recorded page="video" />;
  return (
    <Suspense fallback={<p>Loading video workspace…</p>}>
      <VideoWorkspace />
    </Suspense>
  );
}
