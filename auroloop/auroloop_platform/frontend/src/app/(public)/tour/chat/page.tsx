import type { Metadata } from "next";
import { TourCopilot } from "./TourCopilot";

const TITLE = "Watch Auroloop build a working agent in 60 seconds";
const DESCRIPTION =
  "See Auroloop build and run a real AI agent from start to finish in about 60 seconds. No signup required. Watch how AI agents automate real work before you try it yourself.";
const OG_IMAGE = "https://platform.agpt.co/images/tour-og.png";

export const metadata: Metadata = {
  title: TITLE,
  description: DESCRIPTION,
  alternates: { canonical: "/tour/chat" },
  openGraph: {
    title: TITLE,
    description: DESCRIPTION,
    siteName: "Auroloop",
    type: "website",
    images: [
      {
        url: OG_IMAGE,
        width: 1200,
        height: 630,
        alt: "Auroloop tour — an agent built, run and delivering its first result",
      },
    ],
  },
  twitter: {
    card: "summary_large_image",
    title: TITLE,
    description: DESCRIPTION,
    images: [OG_IMAGE],
  },
};

export default function TourChatPage() {
  return <TourCopilot />;
}
