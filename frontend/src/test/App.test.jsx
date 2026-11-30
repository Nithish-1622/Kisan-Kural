import React from "react";
import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";
import App from "../App";

describe("Desktop shell navigation, same-page Q&A, Organic & Market pages", () => {
  beforeEach(() => {
    window.localStorage.clear();
    window.speechSynthesis = {
      speak: vi.fn(),
      cancel: vi.fn(),
      getVoices: () => [],
    };
    window.SpeechSynthesisUtterance = vi.fn().mockImplementation((text) => ({ text }));
    global.fetch = vi.fn((url, opts = {}) => {
      const u = String(url);
      if (u.includes("/api/health")) {
        return Promise.resolve({
          ok: true,
          json: () => Promise.resolve({ status: "ok", sarvam_enabled: false }),
        });
      }
      if (u.includes("/api/query")) {
        return Promise.resolve({
          ok: true,
          json: () =>
            Promise.resolve({
              query_id: 1,
              status: "answered",
              transcript: "पटना में बारिश होगी क्या?",
              intent: "weather",
              language: "hi",
              district: "Patna",
              answer: "पटना का मौसम साफ़ रहेगा. क्या कोई और सवाल है?",
              speech: {
                speak_text: "पटना का मौसम साफ़ रहेगा. क्या कोई और सवाल है?",
                speech_language: "hi-IN",
                tts_fallback: true,
              },
              data: { days: [] },
            }),
        });
      }
      if (u.includes("/api/organic-guide")) {
        const isSoil = u.includes("category=soil");
        return Promise.resolve({
          ok: true,
          json: () =>
            Promise.resolve({
              language: "hi",
              recipes: isSoil
                ? [
                    {
                      id: "jeevamrutham",
                      category: "soil",
                      title: "जीवामृत (मिट्टी की ताकत)",
                      best_for: "धान और सब्ज़ी के लिए",
                      ingredients: "गोबर, गोमूत्र, गुड़",
                      steps: "4 दिन छाया में चलाएँ",
                      ask_prompt: "जीवामृत कैसे दें?",
                    },
                  ]
                : [
                    {
                      id: "jeevamrutham",
                      category: "soil",
                      title: "जीवामृत (मिट्टी की ताकत)",
                      best_for: "धान और सब्ज़ी के लिए",
                      ingredients: "गोबर, गोमूत्र, गुड़",
                      steps: "4 दिन छाया में चलाएँ",
                      ask_prompt: "जीवामृत कैसे दें?",
                    },
                    {
                      id: "neem_extract",
                      category: "pest",
                      title: "नीम पत्ती का घोल",
                      best_for: "रस चूसने वाले कीट रोकने के लिए",
                      ingredients: "नीम पत्ती, लहसुन",
                      steps: "रात भर भिगोकर छान लें",
                      ask_prompt: "नीम का घोल कैसे बनाएँ?",
                    },
                  ],
              companions: [
                {
                  crop: "tomato",
                  crop_name: "टमाटर",
                  companion_crop: "गेंदा और धनिया",
                  organic_manure: "सड़ी गोबर खाद",
                  watering_tip: "जड़ के पास सिंचाई करें",
                  natural_defense: "खट्टी छाछ छिड़कें",
                },
              ],
            }),
        });
      }
      if (u.includes("/api/reminders") && opts.method === "POST") {
        return Promise.resolve({
          ok: true,
          json: () =>
            Promise.resolve({
              reminder: {
                id: 9,
                task: "खाद डालना",
                date_text: "कल",
                time_text: "सुबह 7:00",
                status: "pending",
              },
            }),
        });
      }
      if (u.includes("/api/reminders")) {
        return Promise.resolve({
          ok: true,
          json: () => Promise.resolve({ reminders: [] }),
        });
      }
      if (u.includes("/api/callback")) {
        return Promise.resolve({
          ok: true,
          json: () => Promise.resolve({ tickets: [] }),
        });
      }
      if (u.includes("/api/mandi-prices")) {
        return Promise.resolve({
          ok: true,
          json: () => Promise.resolve({ demo: false, mandis: [] }),
        });
      }
      if (u.includes("/api/weather")) {
        return Promise.resolve({
          ok: true,
          json: () => Promise.resolve({ demo: false, days: [] }),
        });
      }
      return Promise.resolve({ ok: true, json: () => Promise.resolve({}) });
    });
  });

  it("removes Demo tab, keeps Q&A on Home, and renders Market, Organic, Reminders, and Language", async () => {
    const user = userEvent.setup();
    render(<App />);

    const sidebarNav = screen.getByRole("navigation", { name: "Primary navigation" });
    expect(within(sidebarNav).getAllByRole("button")).toHaveLength(5);
    expect(within(sidebarNav).queryByRole("button", { name: "டெமோ" })).not.toBeInTheDocument();

    // Switch language to Hindi from topbar
    const topbarGroup = screen.getByRole("group", { name: "மொழி" });
    await user.click(within(topbarGroup).getByRole("button", { name: /हिन्दी \(Hindi\)/i }));
    expect(window.localStorage.getItem("kk_language")).toBe("hi");

    const main = screen.getByRole("main");

    // Ask a question on Home and verify the answer appears on the SAME page
    const input = within(main).getByLabelText("यहाँ सवाल लिखें...");
    await user.type(input, "पटना में बारिश होगी क्या?");
    await user.click(within(main).getByRole("button", { name: "भेजें" }));

    expect(
      await within(main).findByText("पटना का मौसम साफ़ रहेगा. क्या कोई और सवाल है?")
    ).toBeInTheDocument();

    // Navigate to Mandi & Weather page
    await user.click(within(sidebarNav).getByRole("button", { name: "मंडी" }));
    expect(await within(main).findByRole("heading", { name: "मंडी भाव और मौसम" })).toBeInTheDocument();
    expect(await within(main).findByText("लाइव जानकारी")).toBeInTheDocument();

    // Navigate to Organic Farming page & test filter + companion planner
    await user.click(within(sidebarNav).getByRole("button", { name: "जैविक" }));
    expect(await within(main).findByRole("heading", { name: "जैविक खेती गाइड" })).toBeInTheDocument();
    expect(await within(main).findByText("नीम पत्ती का घोल")).toBeInTheDocument();
    expect(within(main).getByText("गेंदा और धनिया")).toBeInTheDocument();

    await user.click(within(main).getByRole("button", { name: "मिट्टी की ताकत" }));
    expect(await within(main).findByText("जीवामृत (मिट्टी की ताकत)")).toBeInTheDocument();
    expect(within(main).queryByText("नीम पत्ती का घोल")).not.toBeInTheDocument();

    // Navigate to Reminders page and add a reminder
    await user.click(within(sidebarNav).getByRole("button", { name: "याद" }));
    expect(await within(main).findByRole("heading", { name: "रिमाइंडर" })).toBeInTheDocument();
    const remInput = within(main).getByLabelText(/जैसे: कल सुबह/i);
    await user.type(remInput, "कल सुबह खाद डालना याद दिलाना");
    await user.click(within(main).getByRole("button", { name: "सेव करें" }));
    expect(await within(main).findByText("खाद डालना")).toBeInTheDocument();

    // Navigate to Language page
    await user.click(within(sidebarNav).getByRole("button", { name: "भाषा" }));
    expect(await within(main).findByRole("heading", { name: "अपनी भाषा चुनें" })).toBeInTheDocument();
  });
});
