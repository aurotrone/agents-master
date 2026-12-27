import { render, screen } from "@/tests/integrations/test-utils";
import { describe, expect, test } from "vitest";
import { AuroloopBubble } from "./AuroloopBubble";

describe("AuroloopBubble", () => {
  test("shows Otto as the sender label", () => {
    render(<AuroloopBubble text="Hello there." animate={false} />);

    expect(screen.getByText("Otto")).toBeDefined();
    expect(screen.queryByText("Auroloop")).toBeNull();
  });
});
