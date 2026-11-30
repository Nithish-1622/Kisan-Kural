import React from "react";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";
import LanguageScreen from "../screens/LanguageScreen";
import { detectSpokenLanguage } from "../i18n/strings";

describe("Language selection flow", () => {
  beforeEach(() => {
    window.localStorage.clear();
    window.speechSynthesis = {
      speak: vi.fn(),
      cancel: vi.fn(),
      getVoices: () => [],
    };
    window.SpeechSynthesisUtterance = vi.fn().mockImplementation((text) => ({ text }));
  });

  it("renders all four language buttons and saves Tamil when clicked", async () => {
    const user = userEvent.setup();
    const onSelect = vi.fn();

    render(
      <LanguageScreen
        currentLang="ta"
        sarvamEnabled={false}
        onSelect={onSelect}
        onFallback={vi.fn()}
      />
    );

    const tamilBtn = screen.getByRole("button", { name: /தமிழ் \(Tamil\)/i });
    const marathiBtn = screen.getByRole("button", { name: /मराठी \(Marathi\)/i });
    const hindiBtn = screen.getByRole("button", { name: /हिन्दी \(Hindi\)/i });
    const bhojpuriBtn = screen.getByRole("button", { name: /भोजपुरी \(Bhojpuri\)/i });

    expect(tamilBtn).toBeInTheDocument();
    expect(marathiBtn).toBeInTheDocument();
    expect(hindiBtn).toBeInTheDocument();
    expect(bhojpuriBtn).toBeInTheDocument();

    await user.click(tamilBtn);
    expect(window.localStorage.getItem("kk_language")).toBe("ta");
    expect(onSelect).toHaveBeenCalledWith("ta");
  });

  it("shows the Hindi voice note when Bhojpuri is active", () => {
    render(
      <LanguageScreen
        currentLang="bho"
        sarvamEnabled={false}
        onSelect={vi.fn()}
        onFallback={vi.fn()}
      />
    );

    expect(screen.getByRole("status")).toHaveTextContent("हिन्दी आवाज");
  });

  it("detects spoken language names and script variants", () => {
    expect(detectSpokenLanguage("Thamizh")).toBe("ta");
    expect(detectSpokenLanguage("தமிழ்")).toBe("ta");
    expect(detectSpokenLanguage("Marathi")).toBe("mr");
    expect(detectSpokenLanguage("हिंदी")).toBe("hi");
    expect(detectSpokenLanguage("Bhojpuri")).toBe("bho");
    expect(detectSpokenLanguage("hello")).toBeNull();
  });
});
