import type { Metadata } from "next";
import type { ReactNode } from "react";

export const metadata: Metadata = { title: "Billing – Auroloop Platform" };

interface Props {
  children: ReactNode;
}

export default function SettingsBillingLayout({ children }: Props) {
  return children;
}
