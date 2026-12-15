<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>ASIN Cayce Mode</title>
  <style>
    :root {
      --bg: #0e0e14;
      --ink: #e4e4ec;
      --accent: #7df7db;
      --danger: #ff6b6b;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font: 15px/1.5 system-ui, Segoe UI, Roboto, Helvetica, Arial;
      height: 100vh;
      background: radial-gradient(900px 600px at 70% -10%, #16324566, transparent),
                  var(--bg);
      color: var(--ink);
      display: flex;
      flex-direction: column;
      align-items: center;
      padding: 1rem;
    }
    h1, h2 { margin: 0.5rem 0; color: var(--accent); }
    button {
      padding: 0.6rem 1.2rem;
      border: none;
      border-radius: 0.5rem;
      cursor: pointer;
      background: var(--accent);
      color: #111;
      font-weight: bold;
      margin-bottom: 1rem;
    }
    .card {
      background: #1c1c26;
      border: 1px solid #2d2d39;
      border-radius: 1rem;
      padding: 1rem;
      margin: 0.5rem 0;
      width: 100%;
      max-width: 500px;
      box-shadow: 0 2px 6px rgba(0,0,0,0.4);
    }
    .card h3 { margin-top: 0; }
    input, textarea {
      width: 100%;
      padding: 0.5rem;
      margin: 0.3rem 0;
      border-radius: 0.4rem;
      border: none;
      background: #2a2a35;
      color: var(--ink);
    }
    .output {
      margin-top: 0.5rem;
      padding: 0.5rem;
      background: #111;
      border-radius: 0.3rem;
      font-size: 0.9rem;
      white-space: pre-wrap;
    }
  </style>
</head>
<body>
  <h1>Codex Entry</h1>
  <p id="date"></p>
  <button id="toggle">Activate Cayce Mode</button>
  <div id="cards"></div>

  <script>
    // Date display
    document.getElementById("date").textContent =
      "Date (Gregorian): " + new Date().toISOString().slice(0,10);

    // Cayce config
    const cayceConfig = {
      mode: "cayce",
      modules: [
        {
          id: "ideals",
          schema: {
            spirit: "string",
            mind: "string",
            body: "string",
            action: "string",
            date: "date"
          }
        },
        {
          id: "dreams",
          schema: {
            text: "string",
            symbols: ["string"],
            emotion: "string",
            insights: ["string"],
            tiny_act: "string",
            date: "date"
          }
        },
        {
          id: "akashic_reflection",
          inputs: ["ideals", "dreams", "journals"],
          outputs: {
            patterns: ["string"],
            questions: ["string"]
          }
        }
      ]
    };

    const cardsDiv = document.getElementById("cards");
    const toggleBtn = document.getElementById("toggle");

    toggleBtn.addEventListener("click", () => {
      cardsDiv.innerHTML = "";
      if (cayceConfig.mode === "cayce") {
        renderCayceCards();
      }
    });

    function renderCayceCards() {
      // Ideals Card
      const ideals = document.createElement("div");
      ideals.className = "card";
      ideals.innerHTML = `
        <h3>🌟 Ideals</h3>
        <input placeholder="Spirit Ideal" id="spirit"/>
        <input placeholder="Mind Ideal" id="mind"/>
        <input placeholder="Body Ideal" id="body"/>
        <input placeholder="One Action" id="action"/>
        <button onclick="saveIdeals()">Save Ideals</button>
        <div class="output" id="idealsOut"></div>
      `;
      cardsDiv.appendChild(ideals);

      // Dreams Card
      const dreams = document.createElement("div");
      dreams.className = "card";
      dreams.innerHTML = `
        <h3>💤 Dream Journal</h3>
        <textarea placeholder="Record dream..." id="dreamText"></textarea>
        <input placeholder="Symbols (comma separated)" id="symbols"/>
        <input placeholder="Emotion" id="emotion"/>
        <button onclick="saveDream()">Save Dream</button>
        <div class="output" id="dreamOut"></div>
      `;
      cardsDiv.appendChild(dreams);

      // Akashic Reflection Card
      const reflect = document.createElement("div");
      reflect.className = "card";
      reflect.innerHTML = `
        <h3>📜 Akashic Reflection</h3>
        <button onclick="runReflection()">Generate Reflection</button>
        <div class="output" id="reflectionOut"></div>
      `;
      cardsDiv.appendChild(reflect);
    }

    // Functions
    function saveIdeals() {
      const spirit = document.getElementById("spirit").value;
      const mind = document.getElementById("mind").value;
      const body = document.getElementById("body").value;
      const action = document.getElementById("action").value;
      document.getElementById("idealsOut").textContent =
        `Spirit: ${spirit}\nMind: ${mind}\nBody: ${body}\nAction: ${action}`;
    }

    function saveDream() {
      const dream = document.getElementById("dreamText").value;
      const symbols = document.getElementById("symbols").value.split(",");
      const emotion = document.getElementById("emotion").value;
      document.getElementById("dreamOut").textContent =
        `Dream: ${dream}\nSymbols: ${symbols.join(" | ")}\nEmotion: ${emotion}`;
    }

    function runReflection() {
      // Dummy synthesis for now
      const patterns = ["Service", "Balance", "Healing"];
      const questions = [
        "How can I align today’s actions with my ideals?",
        "What lesson repeats in my recent dreams?",
        "Where can I apply Cayce’s spirit-mind-body principle right now?"
      ];
      document.getElementById("reflectionOut").textContent =
        "Patterns: " + patterns.join(", ") +
        "\nQuestions:\n- " + questions.join("\n- ");
    }
  </script>
</body>
</html>