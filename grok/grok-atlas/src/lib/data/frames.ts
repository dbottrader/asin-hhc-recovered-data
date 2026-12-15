import type { TimeFrame } from "./types";

export const FRAMES: TimeFrame[] = [
  {
    id: "now",
    label: "Now",
    start: 1990,
    end: 2027,
    blurb: "Sensor videos, solar cycle 25, contemporary reports",
  },
  {
    id: "instrumental",
    label: "Instrumental",
    start: 1750,
    end: 2027,
    blurb: "Sunspot numbers, magnetometers, modern climate",
  },
  {
    id: "lia",
    label: "Little Ice Age",
    start: 1300,
    end: 1850,
    blurb: "Maunder minimum sits inside a longer cold interval",
  },
  {
    id: "536",
    label: "536 CE",
    start: 520,
    end: 560,
    blurb: "Dust veil, tree rings, Mediterranean texts",
  },
  {
    id: "miyake",
    label: "774 CE",
    start: 750,
    end: 810,
    blurb: "Radiocarbon spike and a thin textual adjacency",
  },
  {
    id: "lba",
    label: "Late Bronze Age",
    start: -1250,
    end: -1100,
    blurb: "Eastern Mediterranean drought and site destructions",
  },
  {
    id: "42ka",
    label: "4.2 ka",
    start: -2300,
    end: -1900,
    blurb: "Megadrought proxies and urban abandonments",
  },
  {
    id: "ancient",
    label: "Ancient",
    start: -3000,
    end: 500,
    blurb: "Holocene civilisations, calendars, early texts",
  },
  {
    id: "deep",
    label: "Deep time",
    start: -45000,
    end: -8000,
    blurb: "Laschamp, Younger Dryas, 8.2 ka",
  },
];
