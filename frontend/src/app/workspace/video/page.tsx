import { Suspense } from "react";
import { VideoWorkspace } from "@/features/video/workspace";

export default function Page() {
  return (
    <Suspense fallback={<p>Loading video workspace…</p>}>
      <VideoWorkspace />
    </Suspense>
  );
}
