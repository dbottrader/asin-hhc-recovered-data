/** Yearly sunspot number, SILSO-like, for the instrumental window. */
export type SolarYear = { year: number; ssn: number };

export const SOLAR_YEARLY: SolarYear[] = [
  { year: 1750, ssn: 70 },
  { year: 1760, ssn: 50 },
  { year: 1770, ssn: 80 },
  { year: 1778, ssn: 154 },
  { year: 1785, ssn: 90 },
  { year: 1790, ssn: 40 },
  { year: 1800, ssn: 20 },
  { year: 1810, ssn: 2 },
  { year: 1816, ssn: 30 },
  { year: 1820, ssn: 15 },
  { year: 1830, ssn: 70 },
  { year: 1837, ssn: 138 },
  { year: 1848, ssn: 124 },
  { year: 1859, ssn: 95 },
  { year: 1870, ssn: 140 },
  { year: 1884, ssn: 75 },
  { year: 1893, ssn: 85 },
  { year: 1907, ssn: 62 },
  { year: 1917, ssn: 104 },
  { year: 1928, ssn: 78 },
  { year: 1937, ssn: 114 },
  { year: 1947, ssn: 152 },
  { year: 1957, ssn: 190 },
  { year: 1968, ssn: 106 },
  { year: 1979, ssn: 155 },
  { year: 1989, ssn: 158 },
  { year: 1996, ssn: 9 },
  { year: 2000, ssn: 119 },
  { year: 2008, ssn: 4 },
  { year: 2014, ssn: 79 },
  { year: 2019, ssn: 4 },
  { year: 2020, ssn: 8 },
  { year: 2021, ssn: 29 },
  { year: 2022, ssn: 83 },
  { year: 2023, ssn: 125 },
  { year: 2024, ssn: 154 },
  { year: 2025, ssn: 146 },
  { year: 2026, ssn: 118 },
];

export type SpaceWeatherRow = {
  id: string;
  date: string;
  year: number;
  eventId: string | null;
  kind: "event" | "control";
  ssn: number;
  goes: string;
  cme: string;
  wind: number;
  bz: number;
  kp: number;
  protons: string;
  moon: string;
  note: string;
};

export const SPACE_WEATHER: SpaceWeatherRow[] = [
  {
    id: "sw-nimitz",
    date: "2004-11-14",
    year: 2004.86,
    eventId: "nimitz-2004",
    kind: "event",
    ssn: 45,
    goes: "quiet–C",
    cme: "none notable",
    wind: 420,
    bz: -2,
    kp: 3,
    protons: "background",
    moon: "waning",
    note: "Cycle 23 declining. No headline flare lock.",
  },
  {
    id: "sw-pr135",
    date: "2025-mid",
    year: 2025.55,
    eventId: "pr135",
    kind: "event",
    ssn: 146,
    goes: "elevated (SC25)",
    cme: "seasonal rate high",
    wind: 480,
    bz: 1,
    kp: 3,
    protons: "background",
    moon: "unknown (date coarse)",
    note: "Background solar activity is high because it is a peak year — that is not a coincidence test.",
  },
  {
    id: "sw-tehran",
    date: "2026-09-20",
    year: 2026.721,
    eventId: "tehran-2026",
    kind: "event",
    ssn: 110,
    goes: "no X-class reported",
    cme: "no Earth-directed major CME identified",
    wind: 390,
    bz: 2,
    kp: 2,
    protons: "background",
    moon: "64% illum., near transit ~19:23 local",
    note: "Simple flare→event lock fails. Moonlit cloud deck is the more immediate sky fact.",
  },
  {
    id: "sw-ctrl-2024-peak",
    date: "2024-05-11",
    year: 2024.36,
    eventId: null,
    kind: "control",
    ssn: 160,
    goes: "X5-class storm interval (May 2024)",
    cme: "Earth-directed, G5 watch",
    wind: 700,
    bz: -20,
    kp: 8,
    protons: "elevated",
    moon: "waxing",
    note: "A genuine extreme solar storm. Used as a control date — extreme solar weather without a privileged UAP claim in this atlas.",
  },
  {
    id: "sw-ctrl-2019-min",
    date: "2019-07-01",
    year: 2019.5,
    eventId: null,
    kind: "control",
    ssn: 3,
    goes: "quiet",
    cme: "none",
    wind: 320,
    bz: 1,
    kp: 1,
    protons: "background",
    moon: "—",
    note: "Deep solar minimum control. If reports were simply ‘solar activity,’ this window should go quiet. Reporting bias still exists.",
  },
  {
    id: "sw-carrington",
    date: "1859-09-02",
    year: 1859.67,
    eventId: "carrington",
    kind: "event",
    ssn: 95,
    goes: "n/a (pre-GOES)",
    cme: "extreme (inferred)",
    wind: 2000,
    bz: -60,
    kp: 9,
    protons: "extreme (inferred)",
    moon: "—",
    note: "Identified geophysics. Low-latitude aurora is not a UAP residual.",
  },
];
