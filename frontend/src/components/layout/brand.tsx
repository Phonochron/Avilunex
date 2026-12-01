import Link from "next/link";
import { ScanLine } from "lucide-react";

export function Brand() {
  return (
    <Link href="/" className="brand" aria-label="Avilunex home">
      <span className="brand-mark">
        <ScanLine size={23} />
      </span>
      <span className="brand-name">Avilunex</span>
    </Link>
  );
}
