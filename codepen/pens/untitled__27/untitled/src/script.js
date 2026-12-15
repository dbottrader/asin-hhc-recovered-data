// --- Data ------------------------------------------------------------------

// 1) Scene config
const sceneConfig = {
  id: "cyberpunk_noir",
  description:
    "A cyberpunk detective scene in Neo-Tokyo 2049, with establishing shot and dialogue sequence",
  shots: [
    {
      id: "establishing_shot",
      type: "establishing",
      duration_seconds: 4.0,
      subject: "Neo-Tokyo's rainy skyline at 3AM",
      action: "slow pan across neon-drenched towers",
      camera_movement: "pan_right",
      special_instructions:
        "Focus on volumetric rain, neon reflections on wet streets, flying cars"
    },
    {
      id: "dialogue_rooftop",
      type: "dialogue_medium",
      duration_seconds: 6.5,
      subject: "Detective Kaito and Informant Sasha",
      action: "tense conversation under flickering neon sign",
      camera_movement: "static",
      focus: "shallow",
      special_instructions:
        "Rain dripping from trench coat, cigarette smoke, dramatic eye contact"
    }
  ],
  global_style: {
    model: "9dhd_r",
    quality_tags: ["masterpiece", "best quality", "8k", "cinematic"],
    cinematic_style: "photorealistic",
    camera_system: "shot on ARRI Alexa 65 with anamorphic lenses",
    negative_prompt:
      "(worst quality, low quality:1.4), blurry, cartoon, anime, deformed, text, watermark, 3d render",
    seed_strategy: "progressive",
    base_seed: 20240115
  },
  output: {
    resolution: [1080, 1920],
    fps: 24,
    interpolation: "film"
  }
};

// 2) Preview payload for frame 1
const previewPayload = {
  prompt:
    "(masterpiece, best quality, 8k, ultra detailed:1.4), establishing shot of Neo-Tokyo's rainy skyline at 3AM, slow pan across neon-drenched towers, cinematic wide angle, establishing shot, epic scale, breathtaking vista, volumetric rain, neon reflections on wet streets, flying cars, cyberpunk noir aesthetic, shot on ARRI Alexa 65 with anamorphic lenses, film grain, anamorphic lens flare",
  negative_prompt:
    "(worst quality, low quality:1.4), blurry, cartoon, anime, deformed, text, watermark, 3d render",
  steps: 28,
  cfg_scale: 6.5,
  width: 1080,
  height: 1920,
  sampler_name: "DPM++ 2M Karras",
  seed: 20240115,
  model: "9dhd_r",
  override_settings: {
    sd_model_checkpoint: "9dhd_r.safetensors"
  }
};

// 3) Simulated image descriptions
const frameDescriptions = [
  "frame_0000.png: Extreme wide shot from high vantage point. Neon skyscrapers stretch into rain-soaked distance. Flying cars streak through air like red and blue trails. Japanese kanji holograms flicker. Street level shows tiny figures under umbrellas. Volumetric rain catches light from countless neon signs. ARRI Alexa color grading with teal and orange palette.",
  "frame_0001.png: Pan 15% right. Focus on central skyscraper with massive \"TACHIBANA CORP\" hologram. Rain streaks visible in foreground. Flying vehicle passing close to camera creates motion blur. Reflection of neon lights in puddles on rooftop foreground.",
  "frame_0002.png: Pan 30% right. View down into narrow alley between buildings. Neon signs in Chinese, Japanese, English. Steam rises from manhole covers. Two shadowy figures visible in alley - foreshadowing next shot. Atmospheric perspective with depth fade.",
  "frame_0003.png: Pan 45% right. Medium-wide shot of specific rooftop where dialogue will occur. Rain dripping from edge of roof. Neon sign \"Sakura Lounge\" flickers inconsistently. Empty chairs and table visible. Preparation for character entrance.",
  "frame_0004.png: Pan 60% right. Tight on the rooftop conversation area. First glimpse of characters - Detective Kaito's back, trench coat collar up against rain. Informant Sasha partially visible in shadow. Cigarette smoke mixes with rain vapor. Shallow depth of field."
];

// 4) Metadata for preview
const previewMetadata = {
  scene: "cyberpunk_noir",
  version: "harmony-v1.0",
  generated_at: "2024-01-15T14:30:45.123456Z",
  config_hash: "a1b2c3d4e5f67890",
  frames: [
    {
      index: 0,
      filename: "frame_0000.png",
      seed: 20240115,
      prompt_hash: "f1e2d3c4b5a6",
      shot_id: "establishing_shot",
      time_in_scene: "00:00:00.000",
      generation_time: 4.2,
      dimensions: [1080, 1920],
      size_kb: 5120,
      parameters: {
        steps: 28,
        cfg_scale: 6.5,
        sampler: "DPM++ 2M Karras",
        model: "9dhd_r"
      }
    },
    {
      index: 1,
      filename: "frame_0001.png",
      seed: 20241115,
      prompt_hash: "a6b5c4d3e2f1",
      shot_id: "establishing_shot",
      time_in_scene: "00:00:00.042",
      generation_time: 4.1,
      dimensions: [1080, 1920],
      size_kb: 4980
    }
  ],
  statistics: {
    total_frames: 5,
    total_time_seconds: 20.8,
    average_time_per_frame: 4.16,
    total_size_mb: 25.1,
    success_rate: 1.0
  },
  quality_metrics: {
    consistency_score: 0.92,
    style_adherence: 0.95,
    composition_variety: 0.85
  }
};

// 5) Timeline description for full 252 frames
const timelineBlocks = [
  ["Frames 0-23", "Ultra-wide city panorama, slow right pan begins"],
  ["Frames 24-47", "Pan continues, focus shifts to central district"],
  ["Frames 48-71", "Camera lowers slightly, more street detail visible"],
  ["Frames 72-95", "Settles on target rooftop, prepares for transition"],
  ["Frames 96-119", "Transition – focus racks from city to characters"],
  ["Frames 120-143", "Medium shot – both characters fully visible"],
  ["Frames 144-167", "Over-the-shoulder (Kaito POV of Sasha)"],
  ["Frames 168-191", "Reverse OTS (Sasha POV of Kaito)"],
  ["Frames 192-215", "Close-up on Kaito's face – rain on skin detail"],
  ["Frames 216-239", "Close-up on Sasha's face – neon reflection in eyes"],
  ["Frames 240-251", "Wide two-shot again, conversation intensifying"]
];

// 6) QA report (as YAML-ish text)
const qaReport = `Quality Report for: cyberpunk_noir
----------------------------------
Consistency Checks:
  ✓ Character consistency: 94% (Kaito's coat matches in all shots)
  ✓ Lighting consistency: 91% (Neon colors maintain palette)
  ✓ Style consistency: 96% (Cinematic look maintained)
  ✓ Resolution consistency: 100% (All frames 1080x1920)

Technical Metrics:
  Average generation time: 5.23 seconds/frame
  Memory usage: 8.2GB peak
  GPU utilization: 98% average
  Failed frames: 0/252

Artistic Assessment:
  Composition variety: High (7 distinct shot types)
  Emotional progression: Clear build from establishing to intimate
  Visual storytelling: Strong (environment → characters → emotions)
  Style adherence: Excellent (photorealistic cyberpunk noir)

Recommendations:
  • Consider adding 2-3 insert shots for emotional emphasis
  • Add 1-second buffer at start/end for editing
  • Export ProRes 422 for professional editing pipeline`;

// Console logs by step
const consoleByStep = {
  1: `$ harmony init --output cyberpunk_detective.json
✅ Created scene template: cyberpunk_detective.json`,
  2: `$ harmony validate_config cyberpunk_detective.json
✅ Configuration is valid: cyberpunk_noir

📊 Scene Summary:
  Total duration: 10.5 seconds
  Total frames: 252 frames
  FPS: 24
  Resolution: 1080x1920
  Estimated generation time: ~21 minutes (assuming 5 seconds per frame)
  Storage estimate: ~500MB for PNGs, ~50MB for WebP
  Shot breakdown:
    • establishing_shot: 96 frames (4.0s)
    • dialogue_rooftop: 156 frames (6.5s)`,
  3: `$ harmony generate cyberpunk_detective.json --output-dir ./prev --preview --backend automatic1111
Loading scene: cyberpunk_noir
📸 Generating preview (5 frames)...
🚀 Sending to Automatic1111 API at: http://localhost:7860/sdapi/v1/txt2img
✅ Frame 1/5 generated (seed: 20240115, time: 4.2s)
✅ Frame 2/5 generated (seed: 20241115, time: 4.1s)
✅ Frame 3/5 generated (seed: 20242115, time: 4.3s)
✅ Frame 4/5 generated (seed: 20243115, time: 4.0s)
✅ Frame 5/5 generated (seed: 20244115, time: 4.2s)
🎬 Preview complete! Generated 5 frames in ./prev`,
  4: `$ harmony generate cyberpunk_detective.json --output-dir ./full_render --backend automatic1111
🚀 Starting full render: cyberpunk_noir (252 frames)
📊 Resource check: Need ~2.6GB disk space, estimated 18 minutes
🔗 Connected to backend: Automatic1111 (batch size: 4)
⏳ Generating frames 1-96: establishing_shot...
  [==================================] 100% (96/96, 8m 12s)
⏳ Generating frames 97-252: dialogue_rooftop...
  [==================================] 100% (156/156, 13m 45s)
✅ Render complete! 252 frames in 21m 57s
📁 Output: ./full_render (1.8GB)
📋 Metadata: ./full_render/metadata.json
🎬 Next: Run 'harmony compile-video ./full_render' to create MP4`,
  5: `$ harmony compile-video ./full_render --output cyberpunk_noir.mp4
🎞️  Loading 252 frames (1.8GB)
⚙️  Applying film interpolation (24fps → 48fps)
🎨  Color grading: cinematic teal/orange
🔊  Adding soundscape: rain, city ambience, noir soundtrack
💾  Encoding: H.264, 1080x1920, 10.5 seconds
✅  Video saved: cyberpunk_noir.mp4 (87MB)`,
  6: `Auto-generated quality report written to:
./full_render/quality_report.yaml`
};

const commandByStep = {
  1: "harmony init --output cyberpunk_detective.json",
  2: "harmony validate_config cyberpunk_detective.json",
  3: "harmony generate cyberpunk_detective.json --output-dir ./prev --preview --backend automatic1111",
  4: "harmony generate cyberpunk_detective.json --output-dir ./full_render --backend automatic1111",
  5: "harmony compile-video ./full_render --output cyberpunk_noir.mp4",
  6: "cat ./full_render/quality_report.yaml"
};

// --- Helpers ---------------------------------------------------------------

function pretty(obj) {
  return JSON.stringify(obj, null, 2);
}

function qs(sel) {
  return document.querySelector(sel);
}

function qsa(sel) {
  return Array.from(document.querySelectorAll(sel));
}

// --- Render initial static content -----------------------------------------

function initStaticPanels() {
  qs("#config-json").textContent = pretty(sceneConfig);
  qs("#payload-json").textContent = pretty(previewPayload);
  qs("#metadata-json").textContent = pretty(previewMetadata);
  qs("#qa-yaml").textContent = qaReport;

  const framesOl = qs("#frame-descriptions");
  frameDescriptions.forEach((desc) => {
    const li = document.createElement("li");
    li.textContent = desc;
    framesOl.appendChild(li);
  });

  const timelineUl = qs("#timeline-list");
  timelineBlocks.forEach(([range, text]) => {
    const li = document.createElement("li");
    const span = document.createElement("span");
    span.className = "timeline__range";
    span.textContent = range;
    li.appendChild(span);
    li.append(text);
    timelineUl.appendChild(li);
  });
}

// --- Interactions: steps + tabs -------------------------------------------

function bindSteps() {
  const stepItems = qsa(".steps__item");
  const consoleOut = qs("#console-output");
  const consoleCmd = qs("#console-command");

  stepItems.forEach((item) => {
    item.addEventListener("click", () => {
      const step = item.getAttribute("data-step");
      stepItems.forEach((i) => i.classList.remove("steps__item--active"));
      item.classList.add("steps__item--active");

      consoleCmd.textContent = commandByStep[step] || "";
      consoleOut.textContent = consoleByStep[step] || "";
    });
  });

  // Initialize console with step 1 output
  consoleOut.textContent = consoleByStep["1"];
}

function bindTabs() {
  const tabs = qsa(".tabs__tab");
  const panels = qsa(".tabs__panel");

  tabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      const tabName = tab.getAttribute("data-tab");

      tabs.forEach((t) => t.classList.remove("tabs__tab--active"));
      panels.forEach((p) => p.classList.remove("tabs__panel--active"));

      tab.classList.add("tabs__tab--active");
      const panel = document.querySelector(
        `.tabs__panel[data-panel="${tabName}"]`
      );
      if (panel) panel.classList.add("tabs__panel--active");
    });
  });
}

// --- Boot ------------------------------------------------------------------

document.addEventListener("DOMContentLoaded", () => {
  initStaticPanels();
  bindSteps();
  bindTabs();
});
