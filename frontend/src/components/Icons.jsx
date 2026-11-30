import React from "react";

const baseProps = (size) => ({
  width: size,
  height: size,
  viewBox: "0 0 24 24",
  fill: "none",
  stroke: "currentColor",
  strokeWidth: "1.8",
  strokeLinecap: "round",
  strokeLinejoin: "round",
  style: { flexShrink: 0 },
  "aria-hidden": "true",
});

export function BrandEmblemIcon({ size = 28 }) {
  return (
    <svg {...baseProps(size)}>
      <path
        d="M5 19C5 11.5 10.5 6 19 5c-1 8.5-6.5 14-14 14Z"
        fill="currentColor"
        fillOpacity="0.16"
      />
      <path d="M5 19c4-4 8-7.5 14-14" />
      <path d="M10.5 4.5a4.5 4.5 0 0 1 6.2 0" />
      <path d="M12.5 7a2.5 2.5 0 0 1 3.4 0" />
    </svg>
  );
}

export function MicIcon({ size = 48 }) {
  return (
    <svg {...baseProps(size)}>
      <rect x="9" y="2.5" width="6" height="11" rx="3" fill="currentColor" fillOpacity="0.14" />
      <path d="M5 10.5a7 7 0 0 0 14 0" />
      <path d="M12 17.5V21" />
      <path d="M8.5 21h7" />
    </svg>
  );
}

export function CameraIcon({ size = 28 }) {
  return (
    <svg {...baseProps(size)}>
      <path
        d="M4 8.5a2 2 0 0 1 2-2h2.2l1.3-2h5l1.3 2H18a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2v-9Z"
        fill="currentColor"
        fillOpacity="0.12"
      />
      <circle cx="12" cy="13" r="3.25" />
    </svg>
  );
}

export function SpeakerIcon({ size = 28 }) {
  return (
    <svg {...baseProps(size)}>
      <path d="M4.5 9.5v5h3.8l4.7 4V5.5l-4.7 4H4.5Z" fill="currentColor" fillOpacity="0.14" />
      <path d="M16.2 8.8a4.8 4.8 0 0 1 0 6.4" />
      <path d="M18.8 6.2a8.4 8.4 0 0 1 0 11.6" />
    </svg>
  );
}

export function HomeIcon({ size = 24 }) {
  return (
    <svg {...baseProps(size)}>
      <path
        d="M3.5 10.5 12 3.5l8.5 7V19a1.5 1.5 0 0 1-1.5 1.5h-4.5v-5.5h-5v5.5H5A1.5 1.5 0 0 1 3.5 19v-8.5Z"
        fill="currentColor"
        fillOpacity="0.12"
      />
    </svg>
  );
}

export function BellIcon({ size = 24 }) {
  return (
    <svg {...baseProps(size)}>
      <path
        d="M18 8.5a6 6 0 1 0-12 0c0 5.5-2 7.5-2 7.5h16s-2-2-2-7.5Z"
        fill="currentColor"
        fillOpacity="0.12"
      />
      <path d="M10 19a2 2 0 0 0 4 0" />
    </svg>
  );
}

export function MarketIcon({ size = 24 }) {
  return (
    <svg {...baseProps(size)}>
      <path d="M3.5 9.5h17" />
      <path d="M5 9.5v9a1.5 1.5 0 0 0 1.5 1.5h11A1.5 1.5 0 0 0 19 18.5v-9" />
      <path d="M4.5 4.5h15l1 5h-17l1-5Z" fill="currentColor" fillOpacity="0.12" />
      <path d="M9.5 14h5" />
    </svg>
  );
}

export function TrashIcon({ size = 24 }) {
  return (
    <svg {...baseProps(size)}>
      <path d="M4.5 7h15" />
      <path d="M9.5 7V4.5a1 1 0 0 1 1-1h3a1 1 0 0 1 1 1V7" />
      <path d="M6.5 7l.9 12a1.5 1.5 0 0 0 1.5 1.4h6.2a1.5 1.5 0 0 0 1.5-1.4L17.5 7" fill="currentColor" fillOpacity="0.1" />
      <path d="M10 11v5.5M14 11v5.5" />
    </svg>
  );
}

export function LeafIcon({ size = 24 }) {
  return (
    <svg {...baseProps(size)}>
      <path
        d="M5 19.5C5 11.2 11 5.2 19.5 4.5c-.7 8.5-6.7 14.5-14.5 15Z"
        fill="currentColor"
        fillOpacity="0.14"
      />
      <path d="M5 19.5 13.5 11" />
    </svg>
  );
}

export function SunIcon({ size = 28 }) {
  return (
    <svg {...baseProps(size)}>
      <circle cx="12" cy="12" r="4" fill="currentColor" fillOpacity="0.14" />
      <path d="M12 2.5v2.5M12 19v2.5M5.3 5.3l1.8 1.8M16.9 16.9l1.8 1.8M2.5 12H5M19 12h2.5M5.3 18.7l1.8-1.8M16.9 7.1l1.8-1.8" />
    </svg>
  );
}

export function CloudIcon({ size = 28 }) {
  return (
    <svg {...baseProps(size)}>
      <path
        d="M7 18h10a4 4 0 0 0 .8-7.9A5.5 5.5 0 0 0 7 9.5 3.5 3.5 0 0 0 7 18Z"
        fill="currentColor"
        fillOpacity="0.14"
      />
    </svg>
  );
}

export function RainIcon({ size = 28 }) {
  return (
    <svg {...baseProps(size)}>
      <path
        d="M7 15h10a3.8 3.8 0 0 0 .7-7.5A5 5 0 0 0 7.2 7 3.2 3.2 0 0 0 7 15Z"
        fill="currentColor"
        fillOpacity="0.14"
      />
      <path d="M8.5 18.2 7.5 21M12.5 18.2l-1 2.8M16.5 18.2 15.5 21" />
    </svg>
  );
}

export function PhoneIcon({ size = 24 }) {
  return (
    <svg {...baseProps(size)}>
      <path
        d="M5 4.5h3.6l1.8 4.6-2.2 1.5a11 11 0 0 0 5.2 5.2l1.5-2.2 4.6 1.8V19a1.8 1.8 0 0 1-1.9 1.8A15.2 15.2 0 0 1 3.2 6.4 1.8 1.8 0 0 1 5 4.5Z"
        fill="currentColor"
        fillOpacity="0.12"
      />
    </svg>
  );
}

export function SparkleIcon({ size = 24 }) {
  return (
    <svg {...baseProps(size)}>
      <path
        d="M12 3.5 13.7 8.3 18.5 10l-4.8 1.7L12 16.5l-1.7-4.8L5.5 10l4.8-1.7L12 3.5Z"
        fill="currentColor"
        fillOpacity="0.14"
      />
      <path d="M18.5 16.5v3M17 18h3" />
    </svg>
  );
}

export function GlobeIcon({ size = 24 }) {
  return (
    <svg {...baseProps(size)}>
      <circle cx="12" cy="12" r="9" fill="currentColor" fillOpacity="0.1" />
      <path d="M3.5 12h17" />
      <path d="M12 3a13.5 13.5 0 0 1 3.5 9A13.5 13.5 0 0 1 12 21a13.5 13.5 0 0 1-3.5-9A13.5 13.5 0 0 1 12 3Z" />
    </svg>
  );
}

export function KeyboardIcon({ size = 24 }) {
  return (
    <svg {...baseProps(size)}>
      <rect x="3" y="5.5" width="18" height="13" rx="2.5" fill="currentColor" fillOpacity="0.1" />
      <path d="M7 10h1M11.5 10h1M16 10h1M7 14h10" />
    </svg>
  );
}

export function SendIcon({ size = 24 }) {
  return (
    <svg {...baseProps(size)}>
      <path
        d="m20.5 4.5-17 7 6.5 2.5 2.5 6.5 8-16Z"
        fill="currentColor"
        fillOpacity="0.14"
      />
      <path d="m10 14 10.5-9.5" />
    </svg>
  );
}

export function ArrowRightIcon({ size = 20 }) {
  return (
    <svg {...baseProps(size)}>
      <path d="M5 12h14" />
      <path d="m13 6 6 6-6 6" />
    </svg>
  );
}

export function CheckIcon({ size = 24 }) {
  return (
    <svg {...baseProps(size)}>
      <circle cx="12" cy="12" r="9" fill="currentColor" fillOpacity="0.12" />
      <path d="m8.5 12.2 2.4 2.4 4.8-5" />
    </svg>
  );
}

export function CloseIcon({ size = 24 }) {
  return (
    <svg {...baseProps(size)}>
      <circle cx="12" cy="12" r="9" fill="currentColor" fillOpacity="0.1" />
      <path d="m9 9 6 6M15 9l-6 6" />
    </svg>
  );
}

export function AlertIcon({ size = 24 }) {
  return (
    <svg {...baseProps(size)}>
      <path
        d="M12 3.8 20.5 19a1.2 1.2 0 0 1-1.05 1.8H4.55A1.2 1.2 0 0 1 3.5 19L12 3.8Z"
        fill="currentColor"
        fillOpacity="0.14"
      />
      <path d="M12 9.5v4.5M12 17.2h.01" />
    </svg>
  );
}

export function ClockIcon({ size = 24 }) {
  return (
    <svg {...baseProps(size)}>
      <circle cx="12" cy="12" r="9" fill="currentColor" fillOpacity="0.1" />
      <path d="M12 7.5v4.8l3.2 2" />
    </svg>
  );
}

export function SproutIcon({ size = 24 }) {
  return (
    <svg {...baseProps(size)}>
      <path d="M12 20v-8.5" />
      <path
        d="M12 11.5C12 7.5 8.8 5 4.8 5.2 4.6 9.2 7.2 12 12 11.5Z"
        fill="currentColor"
        fillOpacity="0.14"
      />
      <path
        d="M12 13.5c0-4 3.2-6.5 7.2-6.3.2 4-2.4 6.8-7.2 6.3Z"
        fill="currentColor"
        fillOpacity="0.14"
      />
      <path d="M7 20h10" />
    </svg>
  );
}

export function DropletIcon({ size = 24 }) {
  return (
    <svg {...baseProps(size)}>
      <path
        d="M12 3.5s5.8 6.4 5.8 10.7a5.8 5.8 0 0 1-11.6 0C6.2 9.9 12 3.5 12 3.5Z"
        fill="currentColor"
        fillOpacity="0.14"
      />
      <path d="M9.5 14.5a2.6 2.6 0 0 0 2.5 2.5" />
    </svg>
  );
}

export function ShieldIcon({ size = 24 }) {
  return (
    <svg {...baseProps(size)}>
      <path
        d="M12 3.5 19 6.5v5.3c0 4.6-3 7.8-7 9.2-4-1.4-7-4.6-7-9.2V6.5l7-3Z"
        fill="currentColor"
        fillOpacity="0.12"
      />
      <path d="m9.2 12.2 2 2 3.8-4" />
    </svg>
  );
}

export function SlidersIcon({ size = 24 }) {
  return (
    <svg {...baseProps(size)}>
      <path d="M4 7h10M18 7h2M4 17h4M12 17h8M4 12h7M15 12h5" />
      <circle cx="16" cy="7" r="2" fill="currentColor" fillOpacity="0.14" />
      <circle cx="10" cy="17" r="2" fill="currentColor" fillOpacity="0.14" />
      <circle cx="13" cy="12" r="2" fill="currentColor" fillOpacity="0.14" />
    </svg>
  );
}

export function MessageIcon({ size = 24 }) {
  return (
    <svg {...baseProps(size)}>
      <path
        d="M4.5 6.5A2.5 2.5 0 0 1 7 4h10a2.5 2.5 0 0 1 2.5 2.5v7A2.5 2.5 0 0 1 17 16H9.5L5 19.5V6.5Z"
        fill="currentColor"
        fillOpacity="0.12"
      />
      <path d="M8.5 9h7M8.5 12.2h4.5" />
    </svg>
  );
}

export function MapPinIcon({ size = 24 }) {
  return (
    <svg {...baseProps(size)}>
      <path
        d="M12 20.5s6-5.3 6-10.2a6 6 0 1 0-12 0c0 4.9 6 10.2 6 10.2Z"
        fill="currentColor"
        fillOpacity="0.12"
      />
      <circle cx="12" cy="10.2" r="2.2" />
    </svg>
  );
}

export function TrendIcon({ size = 24 }) {
  return (
    <svg {...baseProps(size)}>
      <path d="M4 19.5h16" />
      <path d="m5.5 14.5 4.2-4.2 3.3 3 5.5-6.3" />
      <path d="M14.5 7h4v4" />
    </svg>
  );
}
