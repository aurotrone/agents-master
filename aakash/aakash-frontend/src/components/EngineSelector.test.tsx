// @vitest-environment jsdom

import { fireEvent, render, screen } from "@testing-library/react";
import { createContext, useContext, type ReactNode } from "react";
import { describe, expect, test, vi } from "vitest";

import { RunEngine } from "@/api/types";

import { RunEngineSelector } from "./EngineSelector";

vi.mock("./ui/select", () => {
  const SelectValueChangeContext = createContext<(value: string) => void>(
    () => {},
  );

  return {
    Select: ({
      children,
      onValueChange,
    }: {
      children?: ReactNode;
      onValueChange?: (value: string) => void;
    }) => (
      <SelectValueChangeContext.Provider value={onValueChange ?? (() => {})}>
        <div>{children}</div>
      </SelectValueChangeContext.Provider>
    ),
    SelectContent: ({ children }: { children?: ReactNode }) => (
      <div>{children}</div>
    ),
    SelectItem: ({
      children,
      value,
    }: {
      children?: ReactNode;
      value: string;
    }) => {
      const onValueChange = useContext(SelectValueChangeContext);
      return (
        <button type="button" onClick={() => onValueChange(value)}>
          {children}
        </button>
      );
    },
    SelectTrigger: ({ children }: { children?: ReactNode }) => (
      <button type="button">{children}</button>
    ),
    SelectValue: ({ children }: { children?: ReactNode }) => (
      <span>{children}</span>
    ),
  };
});

describe("RunEngineSelector", () => {
  test.each([
    [RunEngine.OpenaiCua, "OpenAI CUA"],
    [RunEngine.AnthropicCua, "Anthropic CUA"],
  ])("marks %s as enterprise-only", (engine, label) => {
    render(
      <RunEngineSelector
        value={engine}
        onChange={() => {}}
        availableEngines={[engine]}
      />,
    );

    expect(screen.getAllByText(label).length).toBeGreaterThan(0);
    expect(screen.getAllByText("Enterprise").length).toBeGreaterThan(0);
  });

  test("selecting Default or Aakash 3.0 calls onChange with null or aakash-3.0", () => {
    const onChange = vi.fn();
    render(
      <RunEngineSelector
        value={RunEngine.AakashV2}
        onChange={onChange}
        availableEngines={[RunEngine.AakashV1, RunEngine.AakashV3]}
      />,
    );

    fireEvent.click(screen.getByText("Aakash 3.0"));
    fireEvent.click(screen.getByText("Default"));

    expect(onChange.mock.calls).toEqual([[RunEngine.AakashV3], [null]]);
  });

  test("labels Default with no routing hint", () => {
    const { container } = render(
      <RunEngineSelector value={null} onChange={() => {}} />,
    );

    const defaultItem = screen
      .getAllByRole("button")
      .filter((button) => button.textContent?.includes("Default"));
    expect(defaultItem.map((button) => button.textContent)).toEqual([
      "Default",
      "Default",
    ]);
    expect(container.textContent).not.toMatch(/routing|runs on/i);
  });

  test("offers Aakash 1.0 as Legacy in every workflow, and selecting it pins aakash-1.0", () => {
    const onChange = vi.fn();
    render(<RunEngineSelector value={null} onChange={onChange} />);

    expect(screen.getByText("Legacy")).toBeTruthy();
    fireEvent.click(screen.getByText("Aakash 1.0"));
    expect(onChange.mock.calls).toEqual([[RunEngine.AakashV1]]);
  });

  test("lists Aakash 3.0 right after Default, above Aakash 1.0", () => {
    render(<RunEngineSelector value={null} onChange={() => {}} />);

    const [, ...items] = screen.getAllByRole("button");
    expect(items.map((item) => item.textContent)).toEqual([
      "Default",
      "Aakash 3.0Recommended",
      "Aakash 1.0Legacy",
      "OpenAI CUAEnterprise",
      "Anthropic CUAEnterprise",
    ]);
  });

  test("marks Aakash 3.0 as Recommended", () => {
    render(
      <RunEngineSelector
        value={RunEngine.AakashV3}
        onChange={() => {}}
        availableEngines={[RunEngine.AakashV1, RunEngine.AakashV3]}
      />,
    );

    expect(screen.getAllByText("Aakash 3.0").length).toBeGreaterThan(0);
    expect(screen.getAllByText("Recommended").length).toBeGreaterThan(0);
  });

  test("marks Aakash 2.0 as Legacy", () => {
    render(
      <RunEngineSelector
        value={RunEngine.AakashV2}
        onChange={() => {}}
        availableEngines={[RunEngine.AakashV1, RunEngine.AakashV2]}
      />,
    );

    expect(screen.getAllByText("Aakash 2.0").length).toBeGreaterThan(0);
    expect(screen.getAllByText("Legacy").length).toBeGreaterThan(0);
  });
});
