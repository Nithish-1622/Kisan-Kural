import React from "react";

export default function NatureBackdrop() {
  return (
    <div className="nature-backdrop" aria-hidden="true">
      <div className="sun-glow" />
      <div className="pollen-mote pollen-mote--1" />
      <div className="pollen-mote pollen-mote--2" />
      <div className="pollen-mote pollen-mote--3" />
      <div className="pollen-mote pollen-mote--4" />
      <div className="pollen-mote pollen-mote--5" />

      <svg
        className="hills-svg"
        viewBox="0 0 1440 280"
        preserveAspectRatio="none"
      >
        <path
          className="hill-back"
          d="M0,190 C260,120 480,220 760,150 C1040,80 1240,175 1440,120 L1440,280 L0,280 Z"
        />
        <path
          className="hill-mid"
          d="M0,225 C320,165 620,255 960,185 C1180,140 1330,200 1440,170 L1440,280 L0,280 Z"
        />
        <path
          className="hill-front"
          d="M0,250 C240,220 560,268 900,232 C1160,204 1320,248 1440,235 L1440,280 L0,280 Z"
        />
      </svg>

      <svg className="botanical-corner botanical-corner--right" viewBox="0 0 220 220" fill="none">
        <g className="leaf-sway">
          <path
            d="M195 215C190 145 145 92 72 60"
            stroke="#2B6E4F"
            strokeWidth="4"
            strokeLinecap="round"
          />
          <path
            d="M142 128C115 100 92 108 82 135C108 146 132 145 142 128Z"
            fill="#2B6E4F"
          />
          <path
            d="M170 164C185 130 175 105 148 96C140 124 148 150 170 164Z"
            fill="#529973"
          />
          <path
            d="M112 88C84 62 56 72 48 98C74 108 98 104 112 88Z"
            fill="#529973"
          />
        </g>
      </svg>
    </div>
  );
}
