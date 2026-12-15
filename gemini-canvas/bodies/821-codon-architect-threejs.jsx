import React, { useEffect, useMemo, useRef, useState } from "react";
import {
  Scene, PerspectiveCamera, WebGLRenderer, Color, Fog,
  AmbientLight, DirectionalLight, PointLight,
  BufferGeometry, BufferAttribute, Mesh, MeshStandardMaterial,
  DoubleSide, ACESFilmicToneMapping, OrbitControls,
} from "three";

const h = React.createElement;

const PRESETS = {
  "Organic Lettuce": { m: 7,  m2: 7, n1: 1.5, n2: 8,  n3: 8,  a: 1, b: 1 },
  "Star Coral":      { m: 22, m2: 7, n1: 2.2, n2: 12, n3: 12, a: 1, b: 1 },
  "Layered Ridged":  { m: 12, m2: 6, n1: 0.8, n2: 4,  n3: 12, a: 1, b: 1 },
};

// ---------------------------------------------------------------------------
// Slider — MODULE SCOPE. Stable identity, no remount on every render.
// ---------------------------------------------------------------------------
function Slider({ label, min, max, step, value, onChange, display }) {
  return h("div", { className: "flex flex-col gap-1.5 group" },
    h("div", { className: "flex items-baseline justify-between" },
      h("span", { className: "text-[10px] tracking-[0.14em] font-medium text-[#c9a86a]/80 uppercase group-hover:text-[#c9a86a] transition-colors" }, label),
      h("span", { className: "text-[11px] font-mono text-[#e6f2e6] bg-[#1a2a22]/60 px-1.5 py-0.5 rounded border border-[#c9a86a]/10" },
        display != null ? display : value.toFixed(2))
    ),
    h("div", { className: "relative h-[28px] flex items-center" },
      h("input", {
        type: "range", min, max, step, value,
        onChange: (e) => onChange(parseFloat(e.target.value)),
        className:
          "w-full appearance-none bg-transparent " +
          "[&::-webkit-slider-runnable-track]:h-[2px] [&::-webkit-slider-runnable-track]:bg-[#1e3328] [&::-webkit-slider-runnable-track]:rounded-full " +
          "[&::-webkit-slider-thumb]:appearance-none [&::-webkit-slider-thumb]:w-[12px] [&::-webkit-slider-thumb]:h-[12px] [&::-webkit-slider-thumb]:rounded-full " +
          "[&::-webkit-slider-thumb]:bg-[#c9a86a] [&::-webkit-slider-thumb]:border [&::-webkit-slider-thumb]:border-[#0a0f14] [&::-webkit-slider-thumb]:-mt-[5px] " +
          "[&::-webkit-slider-thumb]:shadow-[0_0_8px_rgba(201,168,106,0.6)] hover:[&::-webkit-slider-thumb]:scale-110 transition-all",
      }),
      h("div", { className: "pointer-events-none absolute left-0 right-0 top-1/2 -translate-y-1/2 h-[2px] bg-gradient-to-r from-[#1e3328] to-[#2a4a38]/50 -z-10 rounded-full" })
    )
  );
}

// ---------------------------------------------------------------------------
// Math
// ---------------------------------------------------------------------------
function sf(angle, m, n1, n2, n3, a, b) {
  const A = Math.max(0.0001, a);
  const B = Math.max(0.0001, b);
  const N1 = Math.max(0.0001, n1);
  const t1 = Math.pow(Math.abs(Math.cos(m * angle / 4) / A), n2);
  const t2 = Math.pow(Math.abs(Math.sin(m * angle / 4) / B), n3);
  const s = t1 + t2;
  return s === 0 ? 0 : Math.pow(s, -1 / N1);
}

function buildGeometry(thetaSegs, phiSegs, W) {
  const verts = [], indices = [], colors = [];
  const cTop = new Color("#8fbc8f");
  const cMid = new Color("#5a8a5a");
  const cBot = new Color("#2f4d35");
  const cRidge = new Color("#4dd0b5");

  const phiA = [], phiR = [];
  for (let i = 0; i <= phiSegs; i++) {
    const phi = -Math.PI / 2 + (i / phiSegs) * Math.PI;
    phiA.push(phi);
    phiR.push(sf(phi, W.m2, W.n1, W.n2, W.n3, W.a, W.b));
  }
  const thetaA = [], thetaR = [];
  for (let j = 0; j <= thetaSegs; j++) {
    const th = (j / thetaSegs) * Math.PI * 2;
    thetaA.push(th);
    thetaR.push(sf(th, W.m, W.n1, W.n2, W.n3, W.a, W.b));
  }

  for (let i = 0; i <= phiSegs; i++) {
    const phi = phiA[i], rPhi = phiR[i];
    const cphi = Math.cos(phi), sphi = Math.sin(phi);
    for (let j = 0; j <= thetaSegs; j++) {
      const th = thetaA[j], rTh = thetaR[j];
      verts.push(
        rTh * Math.cos(th) * rPhi * cphi,
        rTh * Math.sin(th) * rPhi * cphi,
        rPhi * sphi
      );
      const vLat = (phi + Math.PI / 2) / Math.PI;
      const ridge = Math.pow(Math.abs(Math.sin(W.m * th / 2)), 6);
      const c = new Color();
      if (vLat < 0.5) c.lerpColors(cBot, cMid, vLat * 2);
      else            c.lerpColors(cMid, cTop, (vLat - 0.5) * 2);
      c.lerp(cRidge, ridge * 0.18);
      c.multiplyScalar(0.85 + Math.min(1, rTh / 1.5) * 0.3);
      colors.push(c.r, c.g, c.b);
    }
  }

  for (let i = 0; i < phiSegs; i++) {
    for (let j = 0; j < thetaSegs; j++) {
      const a = i * (thetaSegs + 1) + j;
      const b = a + thetaSegs + 1;
      indices.push(a, b, a + 1, b, b + 1, a + 1);
    }
  }
  return { verts, indices, colors };
}

// ---------------------------------------------------------------------------
// Main component
// ---------------------------------------------------------------------------
export default function SuperformulaExplorer() {
  const containerRef = useRef(null);
  const canvasRef = useRef(null);
  const solidRef = useRef(null);
  const wireRef = useRef(null);
  const controlsRef = useRef(null);

  const [W, setW] = useState(PRESETS["Organic Lettuce"]);
  const [autoRotate, setAutoRotate] = useState(true);
  const [showRidge, setShowRidge] = useState(true);

  const grid = useMemo(() => ({ theta: 100, phi: 50 }), []);
  const geomData = useMemo(() => buildGeometry(grid.theta, grid.phi, W), [grid, W]);

  // FIX: actual vertex count is (θ+1)*(φ+1), not θ*φ.
  const vertexCount = (grid.theta + 1) * (grid.phi + 1);

  // --- Scene setup (once) --------------------------------------------------
  useEffect(() => {
    const canvas = canvasRef.current, container = containerRef.current;
    if (!canvas || !container) return;

    const scene = new Scene();
    scene.fog = new Fog("#0a0f14", 6, 14);

    const camera = new PerspectiveCamera(38, container.clientWidth / container.clientHeight, 0.1, 100);
    camera.position.set(0.2, -2.4, 1.6);

    const renderer = new WebGLRenderer({ canvas, antialias: true, alpha: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setClearColor("#0a0f14", 1);
    renderer.toneMapping = ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.08;

    scene.add(new AmbientLight("#c8e6c9", 0.5));
    const d1 = new DirectionalLight("#fff8e1", 1.2); d1.position.set( 2,  2,  3); scene.add(d1);
    const d2 = new DirectionalLight("#8fbc8f", 0.7); d2.position.set(-2, -1, -2); scene.add(d2);
    const p1 = new PointLight("#c9a86a", 1.4, 10);   p1.position.set( 1.5, 1.5,  1.5); scene.add(p1);
    const p2 = new PointLight("#4ecdc4", 0.85, 8);   p2.position.set(-1.5, 0.6, -1.0); scene.add(p2);

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.08;
    controls.minDistance = 0.8;
    controls.maxDistance = 6;
    controls.autoRotateSpeed = 0.9;

    // FIX: upstream OrbitControls._handleMouseDownDolly has a typo —
    // it calls _updateZoomParameters(clientX, clientX). Patch on the instance
    // so zoom-to-cursor computes a sensible dolly direction.
    controls._handleMouseDownDolly = function (e) {
      this._updateZoomParameters(e.clientX, e.clientY);
      this._dollyStart.set(e.clientX, e.clientY);
    };
    controlsRef.current = controls;

    const solidMat = new MeshStandardMaterial({
      vertexColors: true, roughness: 0.58, metalness: 0.06, side: DoubleSide,
    });
    const solid = new Mesh(new BufferGeometry(), solidMat);
    solidRef.current = solid;
    scene.add(solid);

    const wireMat = new MeshStandardMaterial({
      color: "#4dd0b5", emissive: "#2be5c0", emissiveIntensity: 0.65,
      wireframe: true, transparent: true, opacity: 0.13, roughness: 0.3,
    });
    const wire = new Mesh(new BufferGeometry(), wireMat);
    wire.scale.set(1.0015, 1.0015, 1.0015);
    wireRef.current = wire;
    scene.add(wire);

    const resize = () => {
      const w = container.clientWidth, hh = container.clientHeight;
      renderer.setSize(w, hh, false);
      camera.aspect = w / hh;
      camera.updateProjectionMatrix();
    };
    resize();
    const ro = new ResizeObserver(resize);
    ro.observe(container);

    let raf = 0;
    const loop = () => {
      raf = requestAnimationFrame(loop);
      controls.update();
      renderer.render(scene, camera);
    };
    loop();

    return () => {
      cancelAnimationFrame(raf);
      ro.disconnect();
      solid.geometry.dispose(); solidMat.dispose();
      wire.geometry.dispose();  wireMat.dispose();
      scene.clear();
      controls.dispose();
      renderer.dispose();
    };
  }, []);

  // --- Toggles -------------------------------------------------------------
  useEffect(() => { if (controlsRef.current) controlsRef.current.autoRotate = autoRotate; }, [autoRotate]);
  useEffect(() => { if (wireRef.current)     wireRef.current.visible = showRidge;     }, [showRidge]);

  // --- Geometry swap. Solid + wireframe now share one BufferGeometry. ------
  useEffect(() => {
    const solid = solidRef.current, wire = wireRef.current;
    if (!solid || !wire) return;

    const { verts, indices, colors } = geomData;

    let maxR = 0;
    for (let i = 0; i < verts.length; i += 3) {
      const r = Math.hypot(verts[i], verts[i + 1], verts[i + 2]);
      if (r > maxR) maxR = r;
    }
    const s = maxR > 0 ? 1.55 / maxR : 1;
    const pos = new Float32Array(verts.length);
    for (let i = 0; i < verts.length; i++) pos[i] = verts[i] * s;

    const g = new BufferGeometry();
    g.setAttribute("position", new BufferAttribute(pos, 3));
    g.setAttribute("color",    new BufferAttribute(new Float32Array(colors), 3));
    g.setIndex(indices);
    g.computeVertexNormals();

    const oldSolid = solid.geometry;
    const oldWire  = wire.geometry;

    solid.geometry = g;
    wire.geometry  = g;                    // ← shared, no .clone() per update

    if (oldSolid && oldSolid !== oldWire) oldWire.dispose();  // first swap only
    oldSolid.dispose();
  }, [geomData]);

  const update = (k, v) => setW((prev) => ({ ...prev, [k]: v }));

  // -------------------------------------------------------------------------
  return h("div", {
    ref: containerRef,
    className: "relative w-full h-[100dvh] bg-[#0a0f14] text-[#e6f2e6] overflow-hidden selection:bg-[#c9a86a]/30",
    style: { fontFamily: "'JetBrains Mono', 'SF Mono', monospace" },
  },
    // Decorative background
    h("div", { className: "pointer-events-none absolute inset-0" },
      h("div", { className: "absolute -top-[20%] -left-[10%] w-[60%] h-[60%] bg-[#1a3d2e]/20 blur-[120px] rounded-full" }),
      h("div", { className: "absolute -bottom-[20%] -right-[10%] w-[50%] h-[50%] bg-[#c9a86a]/10 blur-[140px] rounded-full" }),
      h("div", { className: "absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[80%] h-[80%] bg-[#0f1e18]/40 blur-[80px] rounded-full" })
    ),

    h("canvas", { ref: canvasRef, className: "absolute inset-0 w-full h-full" }),

    // Header
    h("div", { className: "pointer-events-none absolute top-0 inset-x-0 z-10 flex flex-col items-center px-3 pt-3 md:pt-4" },
      h("div", { className: "pointer-events-auto w-full max-w-[980px] rounded-[14px] border border-[#c9a86a]/20 bg-[#0f1a15]/70 backdrop-blur-xl shadow-[0_8px_40px_rgba(0,0,0,0.6),inset_0_1px_0_rgba(201,168,106,0.15)]" },
        h("div", { className: "flex flex-col md:flex-row items-center justify-between gap-2 md:gap-4 px-4 md:px-6 py-3" },
          h("div", { className: "flex items-center gap-3" },
            h("div", { className: "w-7 h-7 rounded-full bg-gradient-to-br from-[#c9a86a] to-[#8a6d3e] flex items-center justify-center shadow-[0_0_12px_rgba(201,168,106,0.5)]" },
              h("span", { className: "text-[11px] font-bold text-[#0a0f14] tracking-widest" }, "G")
            ),
            h("div", null,
              h("h1", { className: "text-[12px] md:text-[13px] tracking-[0.18em] font-semibold text-[#f0e6d2] uppercase" }, "Gielis Superformula Explorer"),
              h("div", { className: "text-[10px] tracking-widest text-[#8aa89a] uppercase" }, "3D Spherical Product • Real-time")
            )
          ),

          // Formula chip — now templated from W
          h("div", { className: "flex-1 md:ml-8 overflow-x-auto scrollbar-none" },
            h("div", { className: "flex items-center gap-2 text-[11px] md:text-[12px] font-mono leading-none whitespace-nowrap" },
              h("span", { className: "text-[#6b8a7a]" }, "r(θ,φ)="),
              h("span", { className: "px-2 py-1 rounded bg-[#1a2a22] border border-[#c9a86a]/10 text-[#d8e8d8]" },
                "[ |cos(", W.m, "θ/4)/", W.a.toFixed(2), "|",
                h("sup", null, W.n2),
                " + |sin(", W.m, "θ/4)/", W.b.toFixed(2), "|",
                h("sup", null, W.n3),
                " ]",
                h("sup", null, "-1/", W.n1)
              ),
              h("span", { className: "text-[#6b8a7a] hidden md:inline" }, "×"),
              h("span", { className: "px-2 py-1 rounded bg-[#1a2a22] border border-[#4dd0b5]/20 text-[#b8e8dc] hidden md:inline-block" }, "spherical product → xyz")
            )
          ),

          h("div", { className: "flex items-center gap-2" },
            h("button", {
              onClick: () => setAutoRotate((v) => !v),
              className: `text-[10px] tracking-widest uppercase px-3 py-1.5 rounded-full border transition-all ${autoRotate
                ? "bg-[#c9a86a]/15 border-[#c9a86a]/40 text-[#f0e6d2] shadow-[0_0_10px_rgba(201,168,106,0.25)]"
                : "bg-[#1a2a22] border-[#2a3f35] text-[#7a9a8a]"}`,
            }, "● ", autoRotate ? "Auto" : "Manual"),
            h("button", {
              onClick: () => setShowRidge((v) => !v),
              className: `text-[10px] tracking-widest uppercase px-3 py-1.5 rounded-full border transition-all ${showRidge
                ? "bg-[#4dd0b5]/15 border-[#4dd0b5]/30 text-[#b8f0e6]"
                : "bg-[#1a2a22] border-[#2a3f35] text-[#7a9a8a]"}`,
            }, "Ridge")
          )
        )
      )
    ),

    // Bottom control panel
    h("div", { className: "absolute bottom-0 inset-x-0 z-10 p-2 md:p-4 flex justify-center pointer-events-none" },
      h("div", { className: "pointer-events-auto w-full max-w-[1080px] rounded-[18px] md:rounded-[20px] border border-[#c9a86a]/20 bg-[#0c1713]/80 backdrop-blur-2xl shadow-[0_-8px_60px_rgba(0,0,0,0.7),inset_0_1px_0_rgba(201,168,106,0.18),inset_0_-1px_0_rgba(0,0,0,0.5)] overflow-hidden" },
        h("div", { className: "h-[1px] w-full bg-gradient-to-r from-transparent via-[#c9a86a]/50 to-transparent" }),
        h("div", { className: "grid grid-cols-1 lg:grid-cols-[1fr_260px] gap-0" },

          // Left: parameters
          h("div", { className: "p-4 md:p-5" },
            h("div", { className: "flex items-center justify-between mb-4" },
              h("div", { className: "flex items-center gap-2" },
                h("div", { className: "w-1 h-4 bg-[#c9a86a] rounded-full" }),
                h("span", { className: "text-[11px] tracking-[0.2em] uppercase text-[#c9a86a] font-semibold" }, "Parameters"),
                h("span", { className: "text-[10px] text-[#5a7a6a] font-mono ml-2 hidden md:inline" },
                  vertexCount, " verts • ", grid.theta, "θ × ", grid.phi, "φ")
              ),
              h("div", { className: "flex gap-1.5" },
                Object.keys(PRESETS).map((k) =>
                  h("button", {
                    key: k,
                    onClick: () => setW(PRESETS[k]),
                    className: "text-[10px] tracking-wide px-2.5 py-1 rounded-full border border-[#c9a86a]/20 bg-[#1a2a22]/70 hover:bg-[#c9a86a]/10 hover:border-[#c9a86a]/40 text-[#c9c2a8] hover:text-[#f0e6d2] transition-colors",
                  }, k)
                )
              )
            ),

            h("div", { className: "grid grid-cols-2 md:grid-cols-4 gap-4 md:gap-6" },
              h(Slider, { label: "m — symmetry",   min: 0,   max: 22, step: 1,    value: W.m,  display: `${W.m}`,  onChange: (v) => update("m",  v) }),
              h(Slider, { label: "m₂ — phi mod",   min: 0,   max: 22, step: 1,    value: W.m2, display: `${W.m2}`, onChange: (v) => update("m2", v) }),
              h(Slider, { label: "n₁ — curvature", min: 0.2, max: 10, step: 0.1,  value: W.n1, onChange: (v) => update("n1", v) }),
              h(Slider, { label: "n₂ — pinch",     min: 0.2, max: 20, step: 0.2,  value: W.n2, onChange: (v) => update("n2", v) }),
              h(Slider, { label: "n₃ — lobe",      min: 0.2, max: 20, step: 0.2,  value: W.n3, onChange: (v) => update("n3", v) }),
              h(Slider, { label: "a — scale X",    min: 0.2, max: 2.5, step: 0.05, value: W.a,  onChange: (v) => update("a",  v) }),
              h(Slider, { label: "b — scale Y",    min: 0.2, max: 2.5, step: 0.05, value: W.b,  onChange: (v) => update("b",  v) }),

              h("div", { className: "flex flex-col gap-1.5 justify-center" },
                h("span", { className: "text-[10px] tracking-[0.14em] uppercase text-[#c9a86a]/60" }, "Formula"),
                h("div", { className: "text-[10px] font-mono leading-[1.4] text-[#8fb0a0] bg-[#0a1410] rounded-lg p-2 border border-[#1e3328]" },
                  "x = r₁·cosθ·r₂·cosφ", h("br"),
                  "y = r₁·sinθ·r₂·cosφ", h("br"),
                  "z = r₂·sinφ"
                )
              )
            )
          ),

          // Right: live readout
          h("div", { className: "border-t lg:border-t-0 lg:border-l border-[#c9a86a]/10 bg-[#0a1410]/60 p-4 md:p-5 flex flex-col gap-3" },
            h("div", { className: "flex items-center gap-2" },
              h("span", { className: "w-1 h-1 rounded-full bg-[#4dd0b5] animate-pulse" }),
              h("span", { className: "text-[10px] tracking-[0.2em] uppercase text-[#4dd0b5]" }, "Live Mesh")
            ),

            h("div", { className: "space-y-2 text-[11px] font-mono" },
              h("div", { className: "flex justify-between" },
                h("span", { className: "text-[#6a8a7a]" }, "r(θ)"),
                h("span", { className: "text-[#d0e8d0] text-right" },
                  "= (|cos(", W.m, "θ/4)/", W.a.toFixed(2), "|^", W.n2,
                  " + |sin(", W.m, "θ/4)/", W.b.toFixed(2), "|^", W.n3,
                  ")^-1/", W.n1
                )
              ),
              h("div", { className: "h-px bg-[#1e3328]" }),
              h("div", { className: "grid grid-cols-2 gap-2" },
                h("div", { className: "rounded bg-[#121f1a] border border-[#1e3328] p-2" },
                  h("div", { className: "text-[9px] uppercase tracking-widest text-[#5a7a6a]" }, "Sym"),
                  h("div", { className: "text-[13px] text-[#f0e6d2]" }, W.m, " lobes")
                ),
                h("div", { className: "rounded bg-[#121f1a] border border-[#1e3328] p-2" },
                  h("div", { className: "text-[9px] uppercase tracking-widest text-[#5a7a6a]" }, "Curv"),
                  h("div", { className: "text-[13px] text-[#8fbc8f]" },
                    W.n1 < 1 ? "sharp" : W.n1 < 3 ? "soft" : "bloated")
                )
              ),
              // FIX: text now matches the actual wireframe color.
              h("div", { className: "text-[10px] leading-[1.5] text-[#7aa08e]" },
                "Drag to orbit • Scroll to zoom • Organic lettuce form emerges at m=7, high n₂/n₃ pinch. Teal wireframe = emissive ridge layer simulating subsurface veins."
              )
            ),

            h("div", { className: "mt-auto pt-2 flex gap-2" },
              h("div", { className: "flex-1 h-8 rounded-full bg-gradient-to-r from-[#8fbc8f]/20 to-[#4dd0b5]/20 border border-[#4dd0b5]/20 flex items-center justify-center gap-2" },
                h("div", { className: "w-2 h-2 rounded-full bg-[#8fbc8f] shadow-[0_0_6px_#8fbc8f]" }),
                h("span", { className: "text-[10px] tracking-widest uppercase text-[#8fbc8f]" }, "#8fbc8f organic")
              )
            )
          )
        )
      )
    ),

    // Vignette
    h("div", { className: "pointer-events-none absolute inset-0 bg-[radial-gradient(ellipse_at_center,transparent_60%,rgba(10,15,20,0.7)_100%)]" }),

    h("style", null, `
      input[type="range"]::-moz-range-track { height:2px; background:#1e3328; border-radius:999px; }
      input[type="range"]::-moz-range-thumb { width:12px; height:12px; border-radius:999px; background:#c9a86a; border:1px solid #0a0f14; box-shadow:0 0 8px rgba(201,168,106,0.6); }
      .scrollbar-none::-webkit-scrollbar { display:none; }
    `)
  );
}