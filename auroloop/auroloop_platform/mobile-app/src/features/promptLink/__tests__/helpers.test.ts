import { MAX_PROMPT_LENGTH, parsePromptLink } from "../helpers";

test("reads the expert and the message from the app's link", () => {
  expect(parsePromptLink("auroloop-app://prompt?expert=expert-1&text=Draft%20the%20report")).toEqual({
    expertID: "expert-1",
    text: "Draft the report",
    dictate: false,
  });
});

test("a link with no expert, or with otto, is for Otto", () => {
  expect(parsePromptLink("auroloop-app://prompt?text=Hi")?.expertID).toBeNull();
  expect(parsePromptLink("auroloop-app://prompt?expert=Otto&text=Hi")?.expertID).toBeNull();
  expect(parsePromptLink("auroloop-app://prompt?expert=%20&text=Hi")?.expertID).toBeNull();
});

test("takes the other ways a prompt link can be written", () => {
  for (const url of [
    "auroloop-app:///prompt?text=Hi",
    "auroloop-app://prompt/?text=Hi",
    "exp+auroloop-mobile://prompt?text=Hi",
    "/prompt?text=Hi",
    "prompt?text=Hi#ignored",
  ]) {
    expect(parsePromptLink(url)?.text).toBe("Hi");
  }
});

test("a link with nothing to say opens an empty composer", () => {
  expect(parsePromptLink("auroloop-app://prompt")).toEqual({
    expertID: null,
    text: "",
    dictate: false,
  });
  expect(parsePromptLink("auroloop-app://prompt?text=%20%0A%20")?.text).toBe("");
});

test("decodes a plus as a space and an encoded plus as a plus", () => {
  expect(parsePromptLink("auroloop-app://prompt?text=1+1%2B1")?.text).toBe("1 1+1");
});

test("keeps the first of a repeated value and ignores a broken one", () => {
  expect(parsePromptLink("auroloop-app://prompt?text=first&text=second")?.text).toBe("first");
  expect(parsePromptLink("auroloop-app://prompt?expert=expert-1&text=%E0%A4%A")).toEqual({
    expertID: "expert-1",
    text: "",
    dictate: false,
  });
});

test("cuts a long message without splitting an emoji", () => {
  const long = "👍".repeat(MAX_PROMPT_LENGTH + 20);
  const text = parsePromptLink(`auroloop-app://prompt?text=${encodeURIComponent(long)}`)?.text;
  expect(Array.from(text ?? "")).toHaveLength(MAX_PROMPT_LENGTH);
  expect(text).toBe("👍".repeat(MAX_PROMPT_LENGTH));
});

test("asks for dictation only when the link says so", () => {
  expect(parsePromptLink("auroloop-app://prompt?dictate=1")?.dictate).toBe(true);
  expect(parsePromptLink("auroloop-app://prompt?dictate=true")?.dictate).toBe(true);
  expect(parsePromptLink("auroloop-app://prompt?dictate=0")?.dictate).toBe(false);
});

test("leaves every other link alone", () => {
  for (const url of [
    "auroloop-app://integrations/oauth?code=abc",
    "auroloop-app://auth/microsoft?code=abc",
    "auroloop-app://prompts?text=Hi",
    "https://example.com/prompt?text=Hi",
    "auroloop-app://chat/prompt?text=Hi",
  ]) {
    expect(parsePromptLink(url)).toBeNull();
  }
});
