// HarmonyOS UI Prototype

import { useState } from "react";

export default function HarmonyUI() {

  const rooms = ["Vault","Resonance","Workshop","Bridge","Expansion","Archive"];

  const [active, setActive] = useState("Vault");

  return (

    <div className="min-h-screen bg-gradient-to-b from-indigo-50 to-white flex flex-col items-center p-8">

      <h1 className="text-3xl font-bold mb-4">HarmonyOS — ASIN HHC</h1>

      <p className="text-gray-600 mb-6">Anchor • Shape • Intention • Number</p>

      <div className="grid grid-cols-3 gap-4">

        {rooms.map(r => (

          <button

            key={r}

            onClick={() => setActive(r)}

            className={`rounded-2xl px-4 py-3 shadow 

              ${active === r ? "bg-indigo-500 text-white" : "bg-white text-indigo-700"}`}

          >

            {r}

          </button>

        ))}

      </div>

      <div className="mt-8 w-full max-w-md text-center border-t pt-4">

        <h2 className="text-xl font-semibold">{active}</h2>

        <p className="text-gray-700 mt-2">

          {active === "Vault" && "Raw data, notes, and images are stored here."}

          {active === "Resonance" && "Patterns and harmonic relationships are examined."}

          {active === "Workshop" && "Prototypes and tests are built."}

          {active === "Bridge" && "Language and diagrams translate the work outward."}

          {active === "Expansion" && "Partnerships, funding, and pilots grow."}

          {active === "Archive" && "Finished nodes are sealed with binary stamps."}

        </p>

      </div>

      <footer className="mt-10 text-xs text-gray-400">

        Binary Seal — 11111101001.1010.10000 (2025-10-16)

      </footer>

    </div>

  );

}