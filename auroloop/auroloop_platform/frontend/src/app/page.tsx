"use client";

import { LoadingSpinner } from "@/components/atoms/LoadingSpinner/LoadingSpinner";
import {
  AUROLOOP_ORGANIZATION,
  serializeStructuredData,
} from "@/lib/structured-data";
import { useRouter } from "next/navigation";
import { useEffect } from "react";

export default function Page() {
  const router = useRouter();

  useEffect(() => {
    router.replace("/home");
  }, [router]);

  return (
    <>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{
          __html: serializeStructuredData(AUROLOOP_ORGANIZATION),
        }}
      />
      <LoadingSpinner size="large" cover />
    </>
  );
}
