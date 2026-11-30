import { beforeEach, describe, expect, it, vi } from "vitest";
import { playReplyAudio, speakText, stopSpeaking } from "../services/speech";

describe("Single-voice speech playback guard", () => {
  beforeEach(() => {
    window.speechSynthesis = {
      speak: vi.fn(),
      cancel: vi.fn(),
      getVoices: () => [],
    };
    window.SpeechSynthesisUtterance = vi.fn().mockImplementation((text) => ({ text }));
  });

  it("does not fall back to browser TTS when AbortError happens from stopSpeaking / StrictMode cleanup", async () => {
    const rejectors = [];
    const playCalls = [];

    window.Audio = vi.fn().mockImplementation(() => {
      const instance = {
        pause: vi.fn(),
        play: vi.fn(() => {
          playCalls.push(instance);
          return new Promise((_, reject) => rejectors.push(reject));
        }),
      };
      return instance;
    });

    const onFallback = vi.fn();
    const payload = {
      speak_text: "வணக்கம்",
      speech_language: "ta-IN",
      audio_base64: "UklGRg==",
      audio_mime: "audio/wav",
      tts_fallback: false,
    };

    // Mount 1 -> Cleanup (pause triggers AbortError) -> Mount 2
    playReplyAudio(payload, "ta", { onFallback });
    stopSpeaking();
    const abortErr = new Error("The play() request was interrupted by a call to pause().");
    abortErr.name = "AbortError";
    rejectors[0](abortErr);

    playReplyAudio(payload, "ta", { onFallback });
    await Promise.resolve();

    expect(playCalls).toHaveLength(2);
    expect(onFallback).not.toHaveBeenCalled();
    expect(window.speechSynthesis.speak).not.toHaveBeenCalled();
  });

  it("ignores stale async speakText calls when superseded by a newer call", async () => {
    let resolveFirst;
    let resolveSecond;
    global.fetch = vi
      .fn()
      .mockImplementationOnce(
        () =>
          new Promise((resolve) => {
            resolveFirst = () =>
              resolve({
                ok: true,
                json: () =>
                  Promise.resolve({
                    speak_text: "first",
                    audio_base64: "QQ==",
                    audio_mime: "audio/wav",
                    tts_fallback: false,
                  }),
              });
          })
      )
      .mockImplementationOnce(
        () =>
          new Promise((resolve) => {
            resolveSecond = () =>
              resolve({
                ok: true,
                json: () =>
                  Promise.resolve({
                    speak_text: "second",
                    audio_base64: "Qg==",
                    audio_mime: "audio/wav",
                    tts_fallback: false,
                  }),
              });
          })
      );

    const played = [];
    window.Audio = vi.fn().mockImplementation((src) => ({
      pause: vi.fn(),
      play: vi.fn(() => {
        played.push(src);
        return Promise.resolve();
      }),
    }));

    const p1 = speakText("first", "ta", { sarvamEnabled: true });
    const p2 = speakText("second", "ta", { sarvamEnabled: true });

    resolveSecond();
    await p2;
    resolveFirst();
    await p1;

    expect(played).toEqual(["data:audio/wav;base64,Qg=="]);
  });
});
