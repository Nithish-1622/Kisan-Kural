# Kisan Kural — design plan

## Subject

A farmer's basic Android phone, held in a field in strong daylight. Wind, pump
noise, one hand busy, data that comes and goes. The farmer may not read; a son,
daughter or neighbour standing beside them might. The screen has to be
readable at arm's length in sun, and the voice has to carry the meaning on its
own.

## Palette (5 named colours)

| Name          | Hex       | Role                                                 |
| ------------- | --------- | ---------------------------------------------------- |
| Soil          | `#3B2414` | All body text, icons, focus ring                     |
| Paddy         | `#2E7D32` | The main action (microphone, "yes", send, call me)   |
| Turmeric      | `#F2B705` | Highlights: listening glow, demo badge, selected tab |
| Chilli        | `#C62828` | "No", delete, safety/emergency                       |
| Husk          | `#FBF3E0` | Page background — sun-dried straw, not stark white   |

Contrast: Soil on Husk ≈ 14:1; white on Paddy ≈ 5.1:1; white on Chilli ≈ 5.6:1;
Soil on Turmeric ≈ 8.7:1. All pass WCAG AA for large and body text.
A light tint of the husk (`#F4E6C4`, "straw") is used only for card fills.

## Type

- **Body and large text:** Noto Sans + Noto Sans Tamil + Noto Sans Devanagari
  (one family, three scripts, consistent stroke). Body 22px, minimum 20px.
- **Display (answers, greeting, mic label):** Baloo 2 / Baloo Thambi 2 — a
  sturdy, rounded, friendly face that covers Devanagari and Tamil.
- Scale: 20 / 22 / 28 / 36 / 44 px. Line length capped at ~28 characters
  (`max-width: 28ch`) for answer text so a reader never loses the line.
- No all-caps labels, no decorative numbering, no single accented word in a
  headline. Fonts are bundled with the app (no CDN) so patchy data does not
  break them.

## The one memorable element

A large paddy-green microphone (≈ 200px) in the centre of the home screen.
While listening it gets a soft turmeric pulse ring, like heat over a field.
Everything else on the screen — camera button, transcript, nav — is flat,
quiet, and secondary.

## Motion

Only as a response to the farmer: mic pulse while listening, a gentle level
bar showing their voice is heard, a spinner-free "thinking" dots line while
waiting. `prefers-reduced-motion` removes the pulse and replaces it with a
thick static turmeric ring. Focus rings: 4px soil outline + husk offset, never
removed.

## Screens

1. **Language** — four big buttons, each showing the language in its own
   script plus the English name; a microphone that hears "Tamil", "Thamizh",
   "தமிழ்", "Marathi", "हिंदी", "Bhojpuri", etc.
2. **Home** — greeting line, giant mic, camera button, live transcript box.
3. **Answer** — the reply in 30–36px text, a speaker button to replay, "wrong
   topic" button, ask-again mic. Safety banner when needed.
4. **Reminders** — list of reminders with delete, and "call me back".
5. **Demo** — mandi prices and two-day weather for the six demo districts,
   plus sample questions that run the full flow without a microphone.

Bottom navigation: four 64px+ icon buttons with short labels in the farmer's
language.

## Review against the brief

| Brief requirement                                  | Plan                                  |
| -------------------------------------------------- | ------------------------------------- |
| Warm, earthy, sunlit; not SaaS / dark dashboard    | Husk background, soil text, no glassy cards or gradients |
| 4–6 named hex values, high contrast                | 5 named colours, all ≥ AA             |
| Tamil + Devanagari body, sturdy display, ≥ 20px    | Noto Sans (3 scripts) + Baloo, 22px body |
| Short line lengths                                 | 28ch cap on answer text               |
| No all-caps, no decorative numbering, no accent word | Checked in CSS and copy             |
| One memorable element — pulsing mic                | Mic is the only large/coloured object on home |
| Motion only as response; reduced motion respected  | Pulse only while listening; media query |
| Visible focus rings                                | `:focus-visible` 4px outline everywhere |
| 64px tap targets, screen-reader labels, keyboard   | `min-height: 64px`, `aria-label` on every button, native buttons |
