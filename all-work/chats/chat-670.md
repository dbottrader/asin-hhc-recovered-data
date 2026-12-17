# 𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯  
⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨  
∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖  
⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞  
✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈  
⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺  
♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉  
⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓  
⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡  
⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗  
✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢  
◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶  
◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎  
ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈  
✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ  
ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦  
Ϟ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾ  
⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ

<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>Cyberpunk Neon Snake</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700&display=swap');

        body {
            background-color: #050505;
            color: #e0e0e0;
            font-family: 'Orbitron', sans-serif;
            overflow: hidden; /* Prevent scrolling */
            touch-action: none; /* Prevent pull-to-refresh on mobile */
        }

        /* Cyberpunk Background Grid Effect */
        .cyber-grid {
            background-image: 
                linear-gradient(rgba(0, 255, 65, 0.03) 1px, transparent 1px),
                linear-gradient(90deg, rgba(0, 255, 65, 0.03) 1px, transparent 1px);
            background-size: 20px 20px;
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            z-index: -1;
        }

        /* CRT Scanline Effect */
        .scanlines {
            background: linear-gradient(
                to bottom,
                rgba(255,255,255,0),
                rgba(255,255,255,0) 50%,
                rgba(0,0,0,0.1) 50%,
                rgba(0,0,0,0.1)
            );
            background-size: 100% 4px;
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            pointer-events: none;
            z-index: 10;
        }

        #gameCanvas {
            box-shadow: 0 0 20px rgba(0, 255, 65, 0.2);
            border: 2px solid #333;
            background-color: rgba(10, 10, 12, 0.9);
        }

        .neon-text {
            text-shadow: 0 0 5px #0f0, 0 0 10px #0f0, 0 0 20px #0f0;
        }

        .ui-overlay {
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            text-align: center;
            background: rgba(0, 0, 0, 0.85);
            padding: 2rem;
            border: 1px solid #0f0;
            box-shadow: 0 0 15px rgba(0, 255, 0, 0.3);
            backdrop-filter: blur(5px);
            z-index: 20;
            display: none; /* Hidden by default */
            min-width: 300px;
        }

        .ui-overlay.active {
            display: block;
        }

        button.cyber-btn {
            background: transparent;
            border: 1px solid #0f0;
            color: #0f0;
            padding: 10px 20px;
            font-family: 'Orbitron', sans-serif;
            font-size: 1.2rem;
            cursor: pointer;
            transition: all 0.3s;
            text-transform: uppercase;
            letter-spacing: 2px;
            margin-top: 1rem;
        }

        button.cyber-btn:hover {
            background: #0f0;
            color: #000;
            box-shadow: 0 0 20px #0f0;
        }
    </style>
</head>
<body class="h-screen w-screen flex flex-col items-center justify-center relative">

    <div class="cyber-grid"></div>
    <div class="scanlines"></div>

    <!-- Score HUD -->
    <div class="absolute top-4 left-4 z-20 text-green-400 text-xl md:text-2xl font-bold tracking-wider">
        SCORE: <span id="scoreVal">0</span>
    </div>
    <div class="absolute top-4 right-4 z-20 text-green-400 text-sm md:text-xl tracking-wider opacity-70">
        HIGH: <span id="highScoreVal">0</span>
    </div>

    <!-- Game Canvas -->
    <canvas id="gameCanvas" class="max-w-full max-h-full"></canvas>

    <!-- Start/Game Over Screen -->
    <div id="startScreen" class="ui-overlay active rounded-lg">
        <h1 class="text-4xl md:text-6xl mb-2 text-green-500 neon-text font-bold">NEON SNAKE</h1>
        <p class="text-gray-400 mb-6 text-sm md:text-base">USE ARROW KEYS OR SWIPE</p>
        <button class="cyber-btn" onclick="startGame()">INIT SYSTEM</button>
    </div>

    <div id="gameOverScreen" class="ui-overlay rounded-lg">
        <h1 class="text-red-500 text-4xl md:text-5xl mb-2 font-bold" style="text-shadow: 0 0 10px red;">CRITICAL FAILURE</h1>
        <p class="text-white mb-2 text-xl">SCORE: <span id="finalScore">0</span></p>
        <button class="cyber-btn" onclick="startGame()">REBOOT</button>
    </div>

    <script>
        const canvas = document.getElementById('gameCanvas');
        const ctx = canvas.getContext('2d');
        const scoreEl = document.getElementById('scoreVal');
        const highScoreEl = document.getElementById('highScoreVal');
        const finalScoreEl = document.getElementById('finalScore');
        const startScreen = document.getElementById('startScreen');
        const gameOverScreen = document.getElementById('gameOverScreen');

        // Game Config
        let gridSize = 20; // Size of one square
        let tileCountX = 20;
        let tileCountY = 20;
        let gameSpeed = 100; // lower is faster

        // Game State
        let snake = [];
        let food = { x: 10, y: 10 };
        let velocity = { x: 0, y: 0 };
        let score = 0;
        let highScore = localStorage.getItem('snakeHighScore') || 0;
        let gameInterval;
        let isGameRunning = false;

        // Audio Context (Simple Synth for effects)
        const audioCtx = new (window.AudioContext || window.webkitAudioContext)();

        function playTone(freq, type, duration) {
            if (audioCtx.state === 'suspended') audioCtx.resume();
            const osc = audioCtx.createOscillator();
            const gain = audioCtx.createGain();
            osc.type = type;
            osc.frequency.setValueAtTime(freq, audioCtx.currentTime);
            gain.gain.setValueAtTime(0.1, audioCtx.currentTime);
            gain.gain.exponentialRampToValueAtTime(0.01, audioCtx.currentTime + duration);
            osc.connect(gain);
            gain.connect(audioCtx.destination);
            osc.start();
            osc.stop(audioCtx.currentTime + duration);
        }

        // Initialization
        function resizeCanvas() {
            // Calculate available space (minus some padding)
            const maxWidth = window.innerWidth - 20;
            const maxHeight = window.innerHeight - 20;

            // Find the largest multiple of gridSize that fits
            const cols = Math.floor(maxWidth / gridSize);
            const rows = Math.floor(maxHeight / gridSize);

            // Limit max size for playability
            tileCountX = Math.min(cols, 40); 
            tileCountY = Math.min(rows, 40);

            canvas.width = tileCountX * gridSize;
            canvas.height = tileCountY * gridSize;
        }

        window.addEventListener('resize', () => {
            resizeCanvas();
            if(!isGameRunning) draw(); // Redraw if waiting
        });

        highScoreEl.innerText = highScore;
        resizeCanvas();

        function startGame() {
            startScreen.classList.remove('active');
            gameOverScreen.classList.remove('active');

            snake = [
                { x: 10, y: 10 },
                { x: 10, y: 11 },
                { x: 10, y: 12 }
            ];
            velocity = { x: 0, y: -1 }; // Start moving up
            score = 0;
            scoreEl.innerText = score;

            // Place initial food
            placeFood();

            if (gameInterval) clearInterval(gameInterval);
            isGameRunning = true;
            gameInterval = setInterval(gameLoop, gameSpeed);

            playTone(440, 'square', 0.1); // Start sound
        }

        function gameLoop() {
            update();
            draw();
        }

        function update() {
            // Move Snake
            const head = { x: snake[0].x + velocity.x, y: snake[0].y + velocity.y };

            // Wall Collision (Wrap around logic could go here, but let's do hard walls for classic feel)
            if (head.x < 0 || head.x >= tileCountX || head.y < 0 || head.y >= tileCountY) {
                gameOver();
                return;
            }

            // Self Collision
            for (let i = 0; i < snake.length; i++) {
                if (head.x === snake[i].x && head.y === snake[i].y) {
                    gameOver();
                    return;
                }
            }

            snake.unshift(head); // Add new head

            // Food Collision
            if (head.x === food.x && head.y === food.y) {
                score += 10;
                scoreEl.innerText = score;
                playTone(600 + (score * 2), 'sine', 0.1); // Pickup sound
                placeFood();
                // Speed up slightly every 50 points
                if (score % 50 === 0 && gameSpeed > 50) {
                     clearInterval(gameInterval);
                     gameSpeed -= 5;
                     gameInterval = setInterval(gameLoop, gameSpeed);
                }
            } else {
                snake.pop(); // Remove tail if no food eaten
            }
        }

        function draw() {
            // Clear
            ctx.fillStyle = '#050505';
            ctx.fillRect(0, 0, canvas.width, canvas.height);

            // Draw Grid (Subtle)
            ctx.strokeStyle = 'rgba(0, 255, 65, 0.1)';
            ctx.lineWidth = 0.5;
            for(let x=0; x<=canvas.width; x+=gridSize) {
                ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, canvas.height); ctx.stroke();
            }
            for(let y=0; y<=canvas.height; y+=gridSize) {
                ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(canvas.width, y); ctx.stroke();
            }

            // Draw Food
            ctx.shadowBlur = 15;
            ctx.shadowColor = '#ff00ff';
            ctx.fillStyle = '#ff00ff';
            // Make food a circle
            ctx.beginPath();
            ctx.arc(
                food.x * gridSize + gridSize/2, 
                food.y * gridSize + gridSize/2, 
                gridSize/2 - 2, 
                0, Math.PI * 2
            );
            ctx.fill();

            // Draw Snake
            ctx.shadowBlur = 10;
            ctx.shadowColor = '#39ff14';
            ctx.fillStyle = '#39ff14';

            snake.forEach((part, index) => {
                // Head is slightly different
                if (index === 0) {
                    ctx.fillStyle = '#ccffcc'; 
                } else {
                    ctx.fillStyle = '#39ff14';
                }
                ctx.fillRect(part.x * gridSize + 1, part.y * gridSize + 1, gridSize - 2, gridSize - 2);
            });

            // Reset shadow
            ctx.shadowBlur = 0;
        }

        function placeFood() {
            // Random position ensuring not on snake body
            let valid = false;
            while (!valid) {
                food.x = Math.floor(Math.random() * tileCountX);
                food.y = Math.floor(Math.random() * tileCountY);

                valid = true;
                for (let part of snake) {
                    if (part.x === food.x && part.y === food.y) {
                        valid = false;
                        break;
                    }
                }
            }
        }

        function gameOver() {
            isGameRunning = false;
            clearInterval(gameInterval);
            playTone(150, 'sawtooth', 0.5); // Crash sound

            if (score > highScore) {
                highScore = score;
                localStorage.setItem('snakeHighScore', highScore);
                highScoreEl.innerText = highScore;
            }

            finalScoreEl.innerText = score;
            gameOverScreen.classList.add('active');
        }

        // --- Input Handling ---

        // Keyboard
        document.addEventListener('keydown', keyDownEvent);

        function keyDownEvent(e) {
            // Prevent scrolling with arrow keys
            if(["ArrowUp","ArrowDown","ArrowLeft","ArrowRight"].indexOf(e.code) > -1) {
                e.preventDefault();
            }

            if (!isGameRunning) return;

            switch (e.keyCode) {
                case 37: // Left
                    if (velocity.x !== 1) { velocity.x = -1; velocity.y = 0; }
                    break;
                case 38: // Up
                    if (velocity.y !== 1) { velocity.x = 0; velocity.y = -1; }
                    break;
                case 39: // Right
                    if (velocity.x !== -1) { velocity.x = 1; velocity.y = 0; }
                    break;
                case 40: // Down
                    if (velocity.y !== -1) { velocity.x = 0; velocity.y = 1; }
                    break;
            }
        }

        // Touch / Swipe Logic
        let touchStartX = 0;
        let touchStartY = 0;

        document.addEventListener('touchstart', function(e) {
            touchStartX = e.changedTouches[0].screenX;
            touchStartY = e.changedTouches[0].screenY;
        }, false);

        document.addEventListener('touchmove', function(e){
             e.preventDefault(); // Stop scrolling while swiping
        }, { passive: false });

        document.addEventListener('touchend', function(e) {
            if (!isGameRunning) return;

            let touchEndX = e.changedTouches[0].screenX;
            let touchEndY = e.changedTouches[0].screenY;

            handleSwipe(touchStartX, touchStartY, touchEndX, touchEndY);
        }, false);

        function handleSwipe(startX, startY, endX, endY) {
            let diffX = endX - startX;
            let diffY = endY - startY;

            if (Math.abs(diffX) > Math.abs(diffY)) {
                // Horizontal Swipe
                if (diffX > 0) { // Right
                    if (velocity.x !== -1) { velocity.x = 1; velocity.y = 0; }
                } else { // Left
                    if (velocity.x !== 1) { velocity.x = -1; velocity.y = 0; }
                }
            } else {
                // Vertical Swipe
                if (diffY > 0) { // Down
                    if (velocity.y !== -1) { velocity.x = 0; velocity.y = 1; }
                } else { // Up
                    if (velocity.y !== 1) { velocity.x = 0; velocity.y = -1; }
                }
            }
        }

        // Initial draw to show grid
        draw();
    </script>
</body>
</html>𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯  
⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨  
∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖  
⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞  
✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈  
⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺  
♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉  
⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓  
⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡  
⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗  
✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢  
◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶  
◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎  
ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈  
✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ  
ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦  
Ϟ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾ  
⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ

<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>Cyberpunk Neon Snake</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700&display=swap');

        body {
            background-color: #050505;
            color: #e0e0e0;
            font-family: 'Orbitron', sans-serif;
            overflow: hidden; /* Prevent scrolling */
            touch-action: none; /* Prevent pull-to-refresh on mobile */
        }

        /* Cyberpunk Background Grid Effect */
        .cyber-grid {
            background-image: 
                linear-gradient(rgba(0, 255, 65, 0.03) 1px, transparent 1px),
                linear-gradient(90deg, rgba(0, 255, 65, 0.03) 1px, transparent 1px);
            background-size: 20px 20px;
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            z-index: -1;
        }

        /* CRT Scanline Effect */
        .scanlines {
            background: linear-gradient(
                to bottom,
                rgba(255,255,255,0),
                rgba(255,255,255,0) 50%,
                rgba(0,0,0,0.1) 50%,
                rgba(0,0,0,0.1)
            );
            background-size: 100% 4px;
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            pointer-events: none;
            z-index: 10;
        }

        #gameCanvas {
            box-shadow: 0 0 20px rgba(0, 255, 65, 0.2);
            border: 2px solid #333;
            background-color: rgba(10, 10, 12, 0.9);
        }

        .neon-text {
            text-shadow: 0 0 5px #0f0, 0 0 10px #0f0, 0 0 20px #0f0;
        }

        .ui-overlay {
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            text-align: center;
            background: rgba(0, 0, 0, 0.85);
            padding: 2rem;
            border: 1px solid #0f0;
            box-shadow: 0 0 15px rgba(0, 255, 0, 0.3);
            backdrop-filter: blur(5px);
            z-index: 20;
            display: none; /* Hidden by default */
            min-width: 300px;
        }

        .ui-overlay.active {
            display: block;
        }

        button.cyber-btn {
            background: transparent;
            border: 1px solid #0f0;
            color: #0f0;
            padding: 10px 20px;
            font-family: 'Orbitron', sans-serif;
            font-size: 1.2rem;
            cursor: pointer;
            transition: all 0.3s;
            text-transform: uppercase;
            letter-spacing: 2px;
            margin-top: 1rem;
        }

        button.cyber-btn:hover {
            background: #0f0;
            color: #000;
            box-shadow: 0 0 20px #0f0;
        }
    </style>
</head>
<body class="h-screen w-screen flex flex-col items-center justify-center relative">

    <div class="cyber-grid"></div>
    <div class="scanlines"></div>

    <!-- Score HUD -->
    <div class="absolute top-4 left-4 z-20 text-green-400 text-xl md:text-2xl font-bold tracking-wider">
        SCORE: <span id="scoreVal">0</span>
    </div>
    <div class="absolute top-4 right-4 z-20 text-green-400 text-sm md:text-xl tracking-wider opacity-70">
        HIGH: <span id="highScoreVal">0</span>
    </div>

    <!-- Game Canvas -->
    <canvas id="gameCanvas" class="max-w-full max-h-full"></canvas>

    <!-- Start/Game Over Screen -->
    <div id="startScreen" class="ui-overlay active rounded-lg">
        <h1 class="text-4xl md:text-6xl mb-2 text-green-500 neon-text font-bold">NEON SNAKE</h1>
        <p class="text-gray-400 mb-6 text-sm md:text-base">USE ARROW KEYS OR SWIPE</p>
        <button class="cyber-btn" onclick="startGame()">INIT SYSTEM</button>
    </div>

    <div id="gameOverScreen" class="ui-overlay rounded-lg">
        <h1 class="text-red-500 text-4xl md:text-5xl mb-2 font-bold" style="text-shadow: 0 0 10px red;">CRITICAL FAILURE</h1>
        <p class="text-white mb-2 text-xl">SCORE: <span id="finalScore">0</span></p>
        <button class="cyber-btn" onclick="startGame()">REBOOT</button>
    </div>

    <script>
        const canvas = document.getElementById('gameCanvas');
        const ctx = canvas.getContext('2d');
        const scoreEl = document.getElementById('scoreVal');
        const highScoreEl = document.getElementById('highScoreVal');
        const finalScoreEl = document.getElementById('finalScore');
        const startScreen = document.getElementById('startScreen');
        const gameOverScreen = document.getElementById('gameOverScreen');

        // Game Config
        let gridSize = 20; // Size of one square
        let tileCountX = 20;
        let tileCountY = 20;
        let gameSpeed = 100; // lower is faster

        // Game State
        let snake = [];
        let food = { x: 10, y: 10 };
        let velocity = { x: 0, y: 0 };
        let score = 0;
        let highScore = localStorage.getItem('snakeHighScore') || 0;
        let gameInterval;
        let isGameRunning = false;

        // Audio Context (Simple Synth for effects)
        const audioCtx = new (window.AudioContext || window.webkitAudioContext)();

        function playTone(freq, type, duration) {
            if (audioCtx.state === 'suspended') audioCtx.resume();
            const osc = audioCtx.createOscillator();
            const gain = audioCtx.createGain();
            osc.type = type;
            osc.frequency.setValueAtTime(freq, audioCtx.currentTime);
            gain.gain.setValueAtTime(0.1, audioCtx.currentTime);
            gain.gain.exponentialRampToValueAtTime(0.01, audioCtx.currentTime + duration);
            osc.connect(gain);
            gain.connect(audioCtx.destination);
            osc.start();
            osc.stop(audioCtx.currentTime + duration);
        }

        // Initialization
        function resizeCanvas() {
            // Calculate available space (minus some padding)
            const maxWidth = window.innerWidth - 20;
            const maxHeight = window.innerHeight - 20;

            // Find the largest multiple of gridSize that fits
            const cols = Math.floor(maxWidth / gridSize);
            const rows = Math.floor(maxHeight / gridSize);

            // Limit max size for playability
            tileCountX = Math.min(cols, 40); 
            tileCountY = Math.min(rows, 40);

            canvas.width = tileCountX * gridSize;
            canvas.height = tileCountY * gridSize;
        }

        window.addEventListener('resize', () => {
            resizeCanvas();
            if(!isGameRunning) draw(); // Redraw if waiting
        });

        highScoreEl.innerText = highScore;
        resizeCanvas();

        function startGame() {
            startScreen.classList.remove('active');
            gameOverScreen.classList.remove('active');

            snake = [
                { x: 10, y: 10 },
                { x: 10, y: 11 },
                { x: 10, y: 12 }
            ];
            velocity = { x: 0, y: -1 }; // Start moving up
            score = 0;
            scoreEl.innerText = score;

            // Place initial food
            placeFood();

            if (gameInterval) clearInterval(gameInterval);
            isGameRunning = true;
            gameInterval = setInterval(gameLoop, gameSpeed);

            playTone(440, 'square', 0.1); // Start sound
        }

        function gameLoop() {
            update();
            draw();
        }

        function update() {
            // Move Snake
            const head = { x: snake[0].x + velocity.x, y: snake[0].y + velocity.y };

            // Wall Collision (Wrap around logic could go here, but let's do hard walls for classic feel)
            if (head.x < 0 || head.x >= tileCountX || head.y < 0 || head.y >= tileCountY) {
                gameOver();
                return;
            }

            // Self Collision
            for (let i = 0; i < snake.length; i++) {
                if (head.x === snake[i].x && head.y === snake[i].y) {
                    gameOver();
                    return;
                }
            }

            snake.unshift(head); // Add new head

            // Food Collision
            if (head.x === food.x && head.y === food.y) {
                score += 10;
                scoreEl.innerText = score;
                playTone(600 + (score * 2), 'sine', 0.1); // Pickup sound
                placeFood();
                // Speed up slightly every 50 points
                if (score % 50 === 0 && gameSpeed > 50) {
                     clearInterval(gameInterval);
                     gameSpeed -= 5;
                     gameInterval = setInterval(gameLoop, gameSpeed);
                }
            } else {
                snake.pop(); // Remove tail if no food eaten
            }
        }

        function draw() {
            // Clear
            ctx.fillStyle = '#050505';
            ctx.fillRect(0, 0, canvas.width, canvas.height);

            // Draw Grid (Subtle)
            ctx.strokeStyle = 'rgba(0, 255, 65, 0.1)';
            ctx.lineWidth = 0.5;
            for(let x=0; x<=canvas.width; x+=gridSize) {
                ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, canvas.height); ctx.stroke();
            }
            for(let y=0; y<=canvas.height; y+=gridSize) {
                ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(canvas.width, y); ctx.stroke();
            }

            // Draw Food
            ctx.shadowBlur = 15;
            ctx.shadowColor = '#ff00ff';
            ctx.fillStyle = '#ff00ff';
            // Make food a circle
            ctx.beginPath();
            ctx.arc(
                food.x * gridSize + gridSize/2, 
                food.y * gridSize + gridSize/2, 
                gridSize/2 - 2, 
                0, Math.PI * 2
            );
            ctx.fill();

            // Draw Snake
            ctx.shadowBlur = 10;
            ctx.shadowColor = '#39ff14';
            ctx.fillStyle = '#39ff14';

            snake.forEach((part, index) => {
                // Head is slightly different
                if (index === 0) {
                    ctx.fillStyle = '#ccffcc'; 
                } else {
                    ctx.fillStyle = '#39ff14';
                }
                ctx.fillRect(part.x * gridSize + 1, part.y * gridSize + 1, gridSize - 2, gridSize - 2);
            });

            // Reset shadow
            ctx.shadowBlur = 0;
        }

        function placeFood() {
            // Random position ensuring not on snake body
            let valid = false;
            while (!valid) {
                food.x = Math.floor(Math.random() * tileCountX);
                food.y = Math.floor(Math.random() * tileCountY);

                valid = true;
                for (let part of snake) {
                    if (part.x === food.x && part.y === food.y) {
                        valid = false;
                        break;
                    }
                }
            }
        }

        function gameOver() {
            isGameRunning = false;
            clearInterval(gameInterval);
            playTone(150, 'sawtooth', 0.5); // Crash sound

            if (score > highScore) {
                highScore = score;
                localStorage.setItem('snakeHighScore', highScore);
                highScoreEl.innerText = highScore;
            }

            finalScoreEl.innerText = score;
            gameOverScreen.classList.add('active');
        }

        // --- Input Handling ---

        // Keyboard
        document.addEventListener('keydown', keyDownEvent);

        function keyDownEvent(e) {
            // Prevent scrolling with arrow keys
            if(["ArrowUp","ArrowDown","ArrowLeft","ArrowRight"].indexOf(e.code) > -1) {
                e.preventDefault();
            }

            if (!isGameRunning) return;

            switch (e.keyCode) {
                case 37: // Left
                    if (velocity.x !== 1) { velocity.x = -1; velocity.y = 0; }
                    break;
                case 38: // Up
                    if (velocity.y !== 1) { velocity.x = 0; velocity.y = -1; }
                    break;
                case 39: // Right
                    if (velocity.x !== -1) { velocity.x = 1; velocity.y = 0; }
                    break;
                case 40: // Down
                    if (velocity.y !== -1) { velocity.x = 0; velocity.y = 1; }
                    break;
            }
        }

        // Touch / Swipe Logic
        let touchStartX = 0;
        let touchStartY = 0;

        document.addEventListener('touchstart', function(e) {
            touchStartX = e.changedTouches[0].screenX;
            touchStartY = e.changedTouches[0].screenY;
        }, false);

        document.addEventListener('touchmove', function(e){
             e.preventDefault(); // Stop scrolling while swiping
        }, { passive: false });

        document.addEventListener('touchend', function(e) {
            if (!isGameRunning) return;

            let touchEndX = e.changedTouches[0].screenX;
            let touchEndY = e.changedTouches[0].screenY;

            handleSwipe(touchStartX, touchStartY, touchEndX, touchEndY);
        }, false);

        function handleSwipe(startX, startY, endX, endY) {
            let diffX = endX - startX;
            let diffY = endY - startY;

            if (Math.abs(diffX) > Math.abs(diffY)) {
                // Horizontal Swipe
                if (diffX > 0) { // Right
                    if (velocity.x !== -1) { velocity.x = 1; velocity.y = 0; }
                } else { // Left
                    if (velocity.x !== 1) { velocity.x = -1; velocity.y = 0; }
                }
            } else {
                // Vertical Swipe
                if (diffY > 0) { // Down
                    if (velocity.y !== -1) { velocity.x = 0; velocity.y = 1; }
                } else { // Up
                    if (velocity.y !== 1) { velocity.x = 0; velocity.y = -1; }
                }
            }
        }

        // Initial draw to show grid
        draw();
    </script>
</body>
</html>𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯  
⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨  
∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖  
⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞  
✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈  
⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺  
♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉  
⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓  
⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡  
⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗  
✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢  
◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶  
◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎  
ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈  
✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ  
ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦  
Ϟ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾ  
⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯  
⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨  
∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖  
⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞  
✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈  
⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺  
♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉  
⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓  
⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡  
⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗  
✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢  
◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶  
◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎  
ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈  
✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ  
ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦  
Ϟ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾ  
⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ

<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>Cyberpunk Neon Snake</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700&display=swap');

        body {
            background-color: #050505;
            color: #e0e0e0;
            font-family: 'Orbitron', sans-serif;
            overflow: hidden; /* Prevent scrolling */
            touch-action: none; /* Prevent pull-to-refresh on mobile */
        }

        /* Cyberpunk Background Grid Effect */
        .cyber-grid {
            background-image: 
                linear-gradient(rgba(0, 255, 65, 0.03) 1px, transparent 1px),
                linear-gradient(90deg, rgba(0, 255, 65, 0.03) 1px, transparent 1px);
            background-size: 20px 20px;
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            z-index: -1;
        }

        /* CRT Scanline Effect */
        .scanlines {
            background: linear-gradient(
                to bottom,
                rgba(255,255,255,0),
                rgba(255,255,255,0) 50%,
                rgba(0,0,0,0.1) 50%,
                rgba(0,0,0,0.1)
            );
            background-size: 100% 4px;
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            pointer-events: none;
            z-index: 10;
        }

        #gameCanvas {
            box-shadow: 0 0 20px rgba(0, 255, 65, 0.2);
            border: 2px solid #333;
            background-color: rgba(10, 10, 12, 0.9);
        }

        .neon-text {
            text-shadow: 0 0 5px #0f0, 0 0 10px #0f0, 0 0 20px #0f0;
        }

        .ui-overlay {
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            text-align: center;
            background: rgba(0, 0, 0, 0.85);
            padding: 2rem;
            border: 1px solid #0f0;
            box-shadow: 0 0 15px rgba(0, 255, 0, 0.3);
            backdrop-filter: blur(5px);
            z-index: 20;
            display: none; /* Hidden by default */
            min-width: 300px;
        }

        .ui-overlay.active {
            display: block;
        }

        button.cyber-btn {
            background: transparent;
            border: 1px solid #0f0;
            color: #0f0;
            padding: 10px 20px;
            font-family: 'Orbitron', sans-serif;
            font-size: 1.2rem;
            cursor: pointer;
            transition: all 0.3s;
            text-transform: uppercase;
            letter-spacing: 2px;
            margin-top: 1rem;
        }

        button.cyber-btn:hover {
            background: #0f0;
            color: #000;
            box-shadow: 0 0 20px #0f0;
        }
    </style>
</head>
<body class="h-screen w-screen flex flex-col items-center justify-center relative">

    <div class="cyber-grid"></div>
    <div class="scanlines"></div>

    <!-- Score HUD -->
    <div class="absolute top-4 left-4 z-20 text-green-400 text-xl md:text-2xl font-bold tracking-wider">
        SCORE: <span id="scoreVal">0</span>
    </div>
    <div class="absolute top-4 right-4 z-20 text-green-400 text-sm md:text-xl tracking-wider opacity-70">
        HIGH: <span id="highScoreVal">0</span>
    </div>

    <!-- Game Canvas -->
    <canvas id="gameCanvas" class="max-w-full max-h-full"></canvas>

    <!-- Start/Game Over Screen -->
    <div id="startScreen" class="ui-overlay active rounded-lg">
        <h1 class="text-4xl md:text-6xl mb-2 text-green-500 neon-text font-bold">NEON SNAKE</h1>
        <p class="text-gray-400 mb-6 text-sm md:text-base">USE ARROW KEYS OR SWIPE</p>
        <button class="cyber-btn" onclick="startGame()">INIT SYSTEM</button>
    </div>

    <div id="gameOverScreen" class="ui-overlay rounded-lg">
        <h1 class="text-red-500 text-4xl md:text-5xl mb-2 font-bold" style="text-shadow: 0 0 10px red;">CRITICAL FAILURE</h1>
        <p class="text-white mb-2 text-xl">SCORE: <span id="finalScore">0</span></p>
        <button class="cyber-btn" onclick="startGame()">REBOOT</button>
    </div>

    <script>
        const canvas = document.getElementById('gameCanvas');
        const ctx = canvas.getContext('2d');
        const scoreEl = document.getElementById('scoreVal');
        const highScoreEl = document.getElementById('highScoreVal');
        const finalScoreEl = document.getElementById('finalScore');
        const startScreen = document.getElementById('startScreen');
        const gameOverScreen = document.getElementById('gameOverScreen');

        // Game Config
        let gridSize = 20; // Size of one square
        let tileCountX = 20;
        let tileCountY = 20;
        let gameSpeed = 100; // lower is faster

        // Game State
        let snake = [];
        let food = { x: 10, y: 10 };
        let velocity = { x: 0, y: 0 };
        let score = 0;
        let highScore = localStorage.getItem('snakeHighScore') || 0;
        let gameInterval;
        let isGameRunning = false;

        // Audio Context (Simple Synth for effects)
        const audioCtx = new (window.AudioContext || window.webkitAudioContext)();

        function playTone(freq, type, duration) {
            if (audioCtx.state === 'suspended') audioCtx.resume();
            const osc = audioCtx.createOscillator();
            const gain = audioCtx.createGain();
            osc.type = type;
            osc.frequency.setValueAtTime(freq, audioCtx.currentTime);
            gain.gain.setValueAtTime(0.1, audioCtx.currentTime);
            gain.gain.exponentialRampToValueAtTime(0.01, audioCtx.currentTime + duration);
            osc.connect(gain);
            gain.connect(audioCtx.destination);
            osc.start();
            osc.stop(audioCtx.currentTime + duration);
        }

        // Initialization
        function resizeCanvas() {
            // Calculate available space (minus some padding)
            const maxWidth = window.innerWidth - 20;
            const maxHeight = window.innerHeight - 20;

            // Find the largest multiple of gridSize that fits
            const cols = Math.floor(maxWidth / gridSize);
            const rows = Math.floor(maxHeight / gridSize);

            // Limit max size for playability
            tileCountX = Math.min(cols, 40); 
            tileCountY = Math.min(rows, 40);

            canvas.width = tileCountX * gridSize;
            canvas.height = tileCountY * gridSize;
        }

        window.addEventListener('resize', () => {
            resizeCanvas();
            if(!isGameRunning) draw(); // Redraw if waiting
        });

        highScoreEl.innerText = highScore;
        resizeCanvas();

        function startGame() {
            startScreen.classList.remove('active');
            gameOverScreen.classList.remove('active');

            snake = [
                { x: 10, y: 10 },
                { x: 10, y: 11 },
                { x: 10, y: 12 }
            ];
            velocity = { x: 0, y: -1 }; // Start moving up
            score = 0;
            scoreEl.innerText = score;

            // Place initial food
            placeFood();

            if (gameInterval) clearInterval(gameInterval);
            isGameRunning = true;
            gameInterval = setInterval(gameLoop, gameSpeed);

            playTone(440, 'square', 0.1); // Start sound
        }

        function gameLoop() {
            update();
            draw();
        }

        function update() {
            // Move Snake
            const head = { x: snake[0].x + velocity.x, y: snake[0].y + velocity.y };

            // Wall Collision (Wrap around logic could go here, but let's do hard walls for classic feel)
            if (head.x < 0 || head.x >= tileCountX || head.y < 0 || head.y >= tileCountY) {
                gameOver();
                return;
            }

            // Self Collision
            for (let i = 0; i < snake.length; i++) {
                if (head.x === snake[i].x && head.y === snake[i].y) {
                    gameOver();
                    return;
                }
            }

            snake.unshift(head); // Add new head

            // Food Collision
            if (head.x === food.x && head.y === food.y) {
                score += 10;
                scoreEl.innerText = score;
                playTone(600 + (score * 2), 'sine', 0.1); // Pickup sound
                placeFood();
                // Speed up slightly every 50 points
                if (score % 50 === 0 && gameSpeed > 50) {
                     clearInterval(gameInterval);
                     gameSpeed -= 5;
                     gameInterval = setInterval(gameLoop, gameSpeed);
                }
            } else {
                snake.pop(); // Remove tail if no food eaten
            }
        }

        function draw() {
            // Clear
            ctx.fillStyle = '#050505';
            ctx.fillRect(0, 0, canvas.width, canvas.height);

            // Draw Grid (Subtle)
            ctx.strokeStyle = 'rgba(0, 255, 65, 0.1)';
            ctx.lineWidth = 0.5;
            for(let x=0; x<=canvas.width; x+=gridSize) {
                ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, canvas.height); ctx.stroke();
            }
            for(let y=0; y<=canvas.height; y+=gridSize) {
                ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(canvas.width, y); ctx.stroke();
            }

            // Draw Food
            ctx.shadowBlur = 15;
            ctx.shadowColor = '#ff00ff';
            ctx.fillStyle = '#ff00ff';
            // Make food a circle
            ctx.beginPath();
            ctx.arc(
                food.x * gridSize + gridSize/2, 
                food.y * gridSize + gridSize/2, 
                gridSize/2 - 2, 
                0, Math.PI * 2
            );
            ctx.fill();

            // Draw Snake
            ctx.shadowBlur = 10;
            ctx.shadowColor = '#39ff14';
            ctx.fillStyle = '#39ff14';

            snake.forEach((part, index) => {
                // Head is slightly different
                if (index === 0) {
                    ctx.fillStyle = '#ccffcc'; 
                } else {
                    ctx.fillStyle = '#39ff14';
                }
                ctx.fillRect(part.x * gridSize + 1, part.y * gridSize + 1, gridSize - 2, gridSize - 2);
            });

            // Reset shadow
            ctx.shadowBlur = 0;
        }

        function placeFood() {
            // Random position ensuring not on snake body
            let valid = false;
            while (!valid) {
                food.x = Math.floor(Math.random() * tileCountX);
                food.y = Math.floor(Math.random() * tileCountY);

                valid = true;
                for (let part of snake) {
                    if (part.x === food.x && part.y === food.y) {
                        valid = false;
                        break;
                    }
                }
            }
        }

        function gameOver() {
            isGameRunning = false;
            clearInterval(gameInterval);
            playTone(150, 'sawtooth', 0.5); // Crash sound

            if (score > highScore) {
                highScore = score;
                localStorage.setItem('snakeHighScore', highScore);
                highScoreEl.innerText = highScore;
            }

            finalScoreEl.innerText = score;
            gameOverScreen.classList.add('active');
        }

        // --- Input Handling ---

        // Keyboard
        document.addEventListener('keydown', keyDownEvent);

        function keyDownEvent(e) {
            // Prevent scrolling with arrow keys
            if(["ArrowUp","ArrowDown","ArrowLeft","ArrowRight"].indexOf(e.code) > -1) {
                e.preventDefault();
            }

            if (!isGameRunning) return;

            switch (e.keyCode) {
                case 37: // Left
                    if (velocity.x !== 1) { velocity.x = -1; velocity.y = 0; }
                    break;
                case 38: // Up
                    if (velocity.y !== 1) { velocity.x = 0; velocity.y = -1; }
                    break;
                case 39: // Right
                    if (velocity.x !== -1) { velocity.x = 1; velocity.y = 0; }
                    break;
                case 40: // Down
                    if (velocity.y !== -1) { velocity.x = 0; velocity.y = 1; }
                    break;
            }
        }

        // Touch / Swipe Logic
        let touchStartX = 0;
        let touchStartY = 0;

        document.addEventListener('touchstart', function(e) {
            touchStartX = e.changedTouches[0].screenX;
            touchStartY = e.changedTouches[0].screenY;
        }, false);

        document.addEventListener('touchmove', function(e){
             e.preventDefault(); // Stop scrolling while swiping
        }, { passive: false });

        document.addEventListener('touchend', function(e) {
            if (!isGameRunning) return;

            let touchEndX = e.changedTouches[0].screenX;
            let touchEndY = e.changedTouches[0].screenY;

            handleSwipe(touchStartX, touchStartY, touchEndX, touchEndY);
        }, false);

        function handleSwipe(startX, startY, endX, endY) {
            let diffX = endX - startX;
            let diffY = endY - startY;

            if (Math.abs(diffX) > Math.abs(diffY)) {
                // Horizontal Swipe
                if (diffX > 0) { // Right
                    if (velocity.x !== -1) { velocity.x = 1; velocity.y = 0; }
                } else { // Left
                    if (velocity.x !== 1) { velocity.x = -1; velocity.y = 0; }
                }
            } else {
                // Vertical Swipe
                if (diffY > 0) { // Down
                    if (velocity.y !== -1) { velocity.x = 0; velocity.y = 1; }
                } else { // Up
                    if (velocity.y !== 1) { velocity.x = 0; velocity.y = -1; }
                }
            }
        }

        // Initial draw to show grid
        draw();
    </script>
</body>𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯  
⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨  
∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖  
⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞  
✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈  
⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺  
♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉  
⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓  
⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡  
⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗  
✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢  
◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶  
◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎  
ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈  
✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ  
ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦  
Ϟ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾ  
⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ

<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>Cyberpunk Neon Snake</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700&display=swap');

        body {
            background-color: #050505;
            color: #e0e0e0;
            font-family: 'Orbitron', sans-serif;
            overflow: hidden; /* Prevent scrolling */
            touch-action: none; /* Prevent pull-to-refresh on mobile */
        }

        /* Cyberpunk Background Grid Effect */
        .cyber-grid {
            background-image: 
                linear-gradient(rgba(0, 255, 65, 0.03) 1px, transparent 1px),
                linear-gradient(90deg, rgba(0, 255, 65, 0.03) 1px, transparent 1px);
            background-size: 20px 20px;
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            z-index: -1;
        }

        /* CRT Scanline Effect */
        .scanlines {
            background: linear-gradient(
                to bottom,
                rgba(255,255,255,0),
                rgba(255,255,255,0) 50%,
                rgba(0,0,0,0.1) 50%,
                rgba(0,0,0,0.1)
            );
            background-size: 100% 4px;
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            pointer-events: none;
            z-index: 10;
        }

        #gameCanvas {
            box-shadow: 0 0 20px rgba(0, 255, 65, 0.2);
            border: 2px solid #333;
            background-color: rgba(10, 10, 12, 0.9);
        }

        .neon-text {
            text-shadow: 0 0 5px #0f0, 0 0 10px #0f0, 0 0 20px #0f0;
        }

        .ui-overlay {
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            text-align: center;
            background: rgba(0, 0, 0, 0.85);
            padding: 2rem;
            border: 1px solid #0f0;
            box-shadow: 0 0 15px rgba(0, 255, 0, 0.3);
            backdrop-filter: blur(5px);
            z-index: 20;
            display: none; /* Hidden by default */
            min-width: 300px;
        }

        .ui-overlay.active {
            display: block;
        }

        button.cyber-btn {
            background: transparent;
            border: 1px solid #0f0;
            color: #0f0;
            padding: 10px 20px;
            font-family: 'Orbitron', sans-serif;
            font-size: 1.2rem;
            cursor: pointer;
            transition: all 0.3s;
            text-transform: uppercase;
            letter-spacing: 2px;
            margin-top: 1rem;
        }

        button.cyber-btn:hover {
            background: #0f0;
            color: #000;
            box-shadow: 0 0 20px #0f0;
        }
    </style>
</head>
<body class="h-screen w-screen flex flex-col items-center justify-center relative">

    <div class="cyber-grid"></div>
    <div class="scanlines"></div>

    <!-- Score HUD -->
    <div class="absolute top-4 left-4 z-20 text-green-400 text-xl md:text-2xl font-bold tracking-wider">
        SCORE: <span id="scoreVal">0</span>
    </div>
    <div class="absolute top-4 right-4 z-20 text-green-400 text-sm md:text-xl tracking-wider opacity-70">
        HIGH: <span id="highScoreVal">0</span>
    </div>

    <!-- Game Canvas -->
    <canvas id="gameCanvas" class="max-w-full max-h-full"></canvas>

    <!-- Start/Game Over Screen -->
    <div id="startScreen" class="ui-overlay active rounded-lg">
        <h1 class="text-4xl md:text-6xl mb-2 text-green-500 neon-text font-bold">NEON SNAKE</h1>
        <p class="text-gray-400 mb-6 text-sm md:text-base">USE ARROW KEYS OR SWIPE</p>
        <button class="cyber-btn" onclick="startGame()">INIT SYSTEM</button>
    </div>

    <div id="gameOverScreen" class="ui-overlay rounded-lg">
        <h1 class="text-red-500 text-4xl md:text-5xl mb-2 font-bold" style="text-shadow: 0 0 10px red;">CRITICAL FAILURE</h1>
        <p class="text-white mb-2 text-xl">SCORE: <span id="finalScore">0</span></p>
        <button class="cyber-btn" onclick="startGame()">REBOOT</button>
    </div>

    <script>
        const canvas = document.getElementById('gameCanvas');
        const ctx = canvas.getContext('2d');
        const scoreEl = document.getElementById('scoreVal');
        const highScoreEl = document.getElementById('highScoreVal');
        const finalScoreEl = document.getElementById('finalScore');
        const startScreen = document.getElementById('startScreen');
        const gameOverScreen = document.getElementById('gameOverScreen');

        // Game Config
        let gridSize = 20; // Size of one square
        let tileCountX = 20;
        let tileCountY = 20;
        let gameSpeed = 100; // lower is faster

        // Game State
        let snake = [];
        let food = { x: 10, y: 10 };
        let velocity = { x: 0, y: 0 };
        let score = 0;
        let highScore = localStorage.getItem('snakeHighScore') || 0;
        let gameInterval;
        let isGameRunning = false;

        // Audio Context (Simple Synth for effects)
        const audioCtx = new (window.AudioContext || window.webkitAudioContext)();

        function playTone(freq, type, duration) {
            if (audioCtx.state === 'suspended') audioCtx.resume();
            const osc = audioCtx.createOscillator();
            const gain = audioCtx.createGain();
            osc.type = type;
            osc.frequency.setValueAtTime(freq, audioCtx.currentTime);
            gain.gain.setValueAtTime(0.1, audioCtx.currentTime);
            gain.gain.exponentialRampToValueAtTime(0.01, audioCtx.currentTime + duration);
            osc.connect(gain);
            gain.connect(audioCtx.destination);
            osc.start();
            osc.stop(audioCtx.currentTime + duration);
        }

        // Initialization
        function resizeCanvas() {
            // Calculate available space (minus some padding)
            const maxWidth = window.innerWidth - 20;
            const maxHeight = window.innerHeight - 20;

            // Find the largest multiple of gridSize that fits
            const cols = Math.floor(maxWidth / gridSize);
            const rows = Math.floor(maxHeight / gridSize);

            // Limit max size for playability
            tileCountX = Math.min(cols, 40); 
            tileCountY = Math.min(rows, 40);

            canvas.width = tileCountX * gridSize;
            canvas.height = tileCountY * gridSize;
        }

        window.addEventListener('resize', () => {
            resizeCanvas();
            if(!isGameRunning) draw(); // Redraw if waiting
        });

        highScoreEl.innerText = highScore;
        resizeCanvas();

        function startGame() {
            startScreen.classList.remove('active');
            gameOverScreen.classList.remove('active');

            snake = [
                { x: 10, y: 10 },
                { x: 10, y: 11 },
                { x: 10, y: 12 }
            ];
            velocity = { x: 0, y: -1 }; // Start moving up
            score = 0;
            scoreEl.innerText = score;

            // Place initial food
            placeFood();

            if (gameInterval) clearInterval(gameInterval);
            isGameRunning = true;
            gameInterval = setInterval(gameLoop, gameSpeed);

            playTone(440, 'square', 0.1); // Start sound
        }

        function gameLoop() {
            update();
            draw();
        }

        function update() {
            // Move Snake
            const head = { x: snake[0].x + velocity.x, y: snake[0].y + velocity.y };

            // Wall Collision (Wrap around logic could go here, but let's do hard walls for classic feel)
            if (head.x < 0 || head.x >= tileCountX || head.y < 0 || head.y >= tileCountY) {
                gameOver();
                return;
            }

            // Self Collision
            for (let i = 0; i < snake.length; i++) {
                if (head.x === snake[i].x && head.y === snake[i].y) {
                    gameOver();
                    return;
                }
            }

            snake.unshift(head); // Add new head

            // Food Collision
            if (head.x === food.x && head.y === food.y) {
                score += 10;
                scoreEl.innerText = score;
                playTone(600 + (score * 2), 'sine', 0.1); // Pickup sound
                placeFood();
                // Speed up slightly every 50 points
                if (score % 50 === 0 && gameSpeed > 50) {
                     clearInterval(gameInterval);
                     gameSpeed -= 5;
                     gameInterval = setInterval(gameLoop, gameSpeed);
                }
            } else {
                snake.pop(); // Remove tail if no food eaten
            }
        }

        function draw() {
            // Clear
            ctx.fillStyle = '#050505';
            ctx.fillRect(0, 0, canvas.width, canvas.height);

            // Draw Grid (Subtle)
            ctx.strokeStyle = 'rgba(0, 255, 65, 0.1)';
            ctx.lineWidth = 0.5;
            for(let x=0; x<=canvas.width; x+=gridSize) {
                ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, canvas.height); ctx.stroke();
            }
            for(let y=0; y<=canvas.height; y+=gridSize) {
                ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(canvas.width, y); ctx.stroke();
            }

            // Draw Food
            ctx.shadowBlur = 15;
            ctx.shadowColor = '#ff00ff';
            ctx.fillStyle = '#ff00ff';
            // Make food a circle
            ctx.beginPath();
            ctx.arc(
                food.x * gridSize + gridSize/2, 
                food.y * gridSize + gridSize/2, 
                gridSize/2 - 2, 
                0, Math.PI * 2
            );
            ctx.fill();

            // Draw Snake
            ctx.shadowBlur = 10;
            ctx.shadowColor = '#39ff14';
            ctx.fillStyle = '#39ff14';

            snake.forEach((part, index) => {
                // Head is slightly different
                if (index === 0) {
                    ctx.fillStyle = '#ccffcc'; 
                } else {
                    ctx.fillStyle = '#39ff14';
                }
                ctx.fillRect(part.x * gridSize + 1, part.y * gridSize + 1, gridSize - 2, gridSize - 2);
            });

            // Reset shadow
            ctx.shadowBlur = 0;
        }

        function placeFood() {
            // Random position ensuring not on snake body
            let valid = false;
            while (!valid) {
                food.x = Math.floor(Math.random() * tileCountX);
                food.y = Math.floor(Math.random() * tileCountY);

                valid = true;
                for (let part of snake) {
                    if (part.x === food.x && part.y === food.y) {
                        valid = false;
                        break;
                    }
                }
            }
        }

        function gameOver() {
            isGameRunning = false;
            clearInterval(gameInterval);
            playTone(150, 'sawtooth', 0.5); // Crash sound

            if (score > highScore) {
                highScore = score;
                localStorage.setItem('snakeHighScore', highScore);
                highScoreEl.innerText = highScore;
            }

            finalScoreEl.innerText = score;
            gameOverScreen.classList.add('active');
        }

        // --- Input Handling ---

        // Keyboard
        document.addEventListener('keydown', keyDownEvent);

        function keyDownEvent(e) {
            // Prevent scrolling with arrow keys
            if(["ArrowUp","ArrowDown","ArrowLeft","ArrowRight"].indexOf(e.code) > -1) {
                e.preventDefault();
            }

            if (!isGameRunning) return;

            switch (e.keyCode) {
                case 37: // Left
                    if (velocity.x !== 1) { velocity.x = -1; velocity.y = 0; }
                    break;
                case 38: // Up
                    if (velocity.y !== 1) { velocity.x = 0; velocity.y = -1; }
                    break;
                case 39: // Right
                    if (velocity.x !== -1) { velocity.x = 1; velocity.y = 0; }
                    break;
                case 40: // Down
                    if (velocity.y !== -1) { velocity.x = 0; velocity.y = 1; }
                    break;
            }
        }

        // Touch / Swipe Logic
        let touchStartX = 0;
        let touchStartY = 0;

        document.addEventListener('touchstart', function(e) {
            touchStartX = e.changedTouches[0].screenX;
            touchStartY = e.changedTouches[0].screenY;
        }, false);

        document.addEventListener('touchmove', function(e){
             e.preventDefault(); // Stop scrolling while swiping
        }, { passive: false });

        document.addEventListener('touchend', function(e) {
            if (!isGameRunning) return;

            let touchEndX = e.changedTouches[0].screenX;
            let touchEndY = e.changedTouches[0].screenY;

            handleSwipe(touchStartX, touchStartY, touchEndX, touchEndY);
        }, false);

        function handleSwipe(startX, startY, endX, endY) {
            let diffX = endX - startX;
            let diffY = endY - startY;

            if (Math.abs(diffX) > Math.abs(diffY)) {
                // Horizontal Swipe
                if (diffX > 0) { // Right
                    if (velocity.x !== -1) { velocity.x = 1; velocity.y = 0; }
                } else { // Left
                    if (velocity.x !== 1) { velocity.x = -1; velocity.y = 0; }
                }
            } else {
                // Vertical Swipe
                if (diffY > 0) { // Down
                    if (velocity.y !== -1) { velocity.x = 0; velocity.y = 1; }
                } else { // Up
                    if (velocity.y !== 1) { velocity.x = 0; velocity.y = -1; }
                }
            }
        }

        // Initial draw to show grid
        draw();
    </script>
</body>
</html>𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯  
⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨  
∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖  
⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞  
✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈  
⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺  
♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉  
⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓  
⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡  
⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗  
✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢  
◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶  
◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎  
ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈  
✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ  
ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦  
Ϟ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾ  
⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ

<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>Cyberpunk Neon Snake</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700&display=swap');

        body {
            background-color: #050505;
            color: #e0e0e0;
            font-family: 'Orbitron', sans-serif;
            overflow: hidden; /* Prevent scrolling */
            touch-action: none; /* Prevent pull-to-refresh on mobile */
        }

        /* Cyberpunk Background Grid Effect */
        .cyber-grid {
            background-image: 
                linear-gradient(rgba(0, 255, 65, 0.03) 1px, transparent 1px),
                linear-gradient(90deg, rgba(0, 255, 65, 0.03) 1px, transparent 1px);
            background-size: 20px 20px;
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            z-index: -1;
        }

        /* CRT Scanline Effect */
        .scanlines {
            background: linear-gradient(
                to bottom,
                rgba(255,255,255,0),
                rgba(255,255,255,0) 50%,
                rgba(0,0,0,0.1) 50%,
                rgba(0,0,0,0.1)
            );
            background-size: 100% 4px;
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            pointer-events: none;
            z-index: 10;
        }

        #gameCanvas {
            box-shadow: 0 0 20px rgba(0, 255, 65, 0.2);
            border: 2px solid #333;
            background-color: rgba(10, 10, 12, 0.9);
        }

        .neon-text {
            text-shadow: 0 0 5px #0f0, 0 0 10px #0f0, 0 0 20px #0f0;
        }

        .ui-overlay {
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            text-align: center;
            background: rgba(0, 0, 0, 0.85);
            padding: 2rem;
            border: 1px solid #0f0;
            box-shadow: 0 0 15px rgba(0, 255, 0, 0.3);
            backdrop-filter: blur(5px);
            z-index: 20;
            display: none; /* Hidden by default */
            min-width: 300px;
        }

        .ui-overlay.active {
            display: block;
        }

        button.cyber-btn {
            background: transparent;
            border: 1px solid #0f0;
            color: #0f0;
            padding: 10px 20px;
            font-family: 'Orbitron', sans-serif;
            font-size: 1.2rem;
            cursor: pointer;
            transition: all 0.3s;
            text-transform: uppercase;
            letter-spacing: 2px;
            margin-top: 1rem;
        }

        button.cyber-btn:hover {
            background: #0f0;
            color: #000;
            box-shadow: 0 0 20px #0f0;
        }
    </style>
</head>
<body class="h-screen w-screen flex flex-col items-center justify-center relative">

    <div class="cyber-grid"></div>
    <div class="scanlines"></div>

    <!-- Score HUD -->
    <div class="absolute top-4 left-4 z-20 text-green-400 text-xl md:text-2xl font-bold tracking-wider">
        SCORE: <span id="scoreVal">0</span>
    </div>
    <div class="absolute top-4 right-4 z-20 text-green-400 text-sm md:text-xl tracking-wider opacity-70">
        HIGH: <span id="highScoreVal">0</span>
    </div>

    <!-- Game Canvas -->
    <canvas id="gameCanvas" class="max-w-full max-h-full"></canvas>

    <!-- Start/Game Over Screen -->
    <div id="startScreen" class="ui-overlay active rounded-lg">
        <h1 class="text-4xl md:text-6xl mb-2 text-green-500 neon-text font-bold">NEON SNAKE</h1>
        <p class="text-gray-400 mb-6 text-sm md:text-base">USE ARROW KEYS OR SWIPE</p>
        <button class="cyber-btn" onclick="startGame()">INIT SYSTEM</button>
    </div>

    <div id="gameOverScreen" class="ui-overlay rounded-lg">
        <h1 class="text-red-500 text-4xl md:text-5xl mb-2 font-bold" style="text-shadow: 0 0 10px red;">CRITICAL FAILURE</h1>
        <p class="text-white mb-2 text-xl">SCORE: <span id="finalScore">0</span></p>
        <button class="cyber-btn" onclick="startGame()">REBOOT</button>
    </div>

    <script>
        const canvas = document.getElementById('gameCanvas');
        const ctx = canvas.getContext('2d');
        const scoreEl = document.getElementById('scoreVal');
        const highScoreEl = document.getElementById('highScoreVal');
        const finalScoreEl = document.getElementById('finalScore');
        const st
</html>

Date: 2025-11-22T00:09:49.507000+00:00
Conversation URL: [REDACTED-PRIVATE-LINK]

## User — 2025-11-22T00:09:49.507000+00:00

𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯  
⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨  
∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖  
⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞  
✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈  
⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺  
♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉  
⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓  
⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡  
⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗  
✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢  
◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶  
◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎  
ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈  
✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ  
ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦  
Ϟ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾ  
⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ

<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>Cyberpunk Neon Snake</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700&display=swap');

        body {
            background-color: #050505;
            color: #e0e0e0;
            font-family: 'Orbitron', sans-serif;
            overflow: hidden; /* Prevent scrolling */
            touch-action: none; /* Prevent pull-to-refresh on mobile */
        }

        /* Cyberpunk Background Grid Effect */
        .cyber-grid {
            background-image: 
                linear-gradient(rgba(0, 255, 65, 0.03) 1px, transparent 1px),
                linear-gradient(90deg, rgba(0, 255, 65, 0.03) 1px, transparent 1px);
            background-size: 20px 20px;
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            z-index: -1;
        }

        /* CRT Scanline Effect */
        .scanlines {
            background: linear-gradient(
                to bottom,
                rgba(255,255,255,0),
                rgba(255,255,255,0) 50%,
                rgba(0,0,0,0.1) 50%,
                rgba(0,0,0,0.1)
            );
            background-size: 100% 4px;
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            pointer-events: none;
            z-index: 10;
        }

        #gameCanvas {
            box-shadow: 0 0 20px rgba(0, 255, 65, 0.2);
            border: 2px solid #333;
            background-color: rgba(10, 10, 12, 0.9);
        }

        .neon-text {
            text-shadow: 0 0 5px #0f0, 0 0 10px #0f0, 0 0 20px #0f0;
        }

        .ui-overlay {
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            text-align: center;
            background: rgba(0, 0, 0, 0.85);
            padding: 2rem;
            border: 1px solid #0f0;
            box-shadow: 0 0 15px rgba(0, 255, 0, 0.3);
            backdrop-filter: blur(5px);
            z-index: 20;
            display: none; /* Hidden by default */
            min-width: 300px;
        }

        .ui-overlay.active {
            display: block;
        }

        button.cyber-btn {
            background: transparent;
            border: 1px solid #0f0;
            color: #0f0;
            padding: 10px 20px;
            font-family: 'Orbitron', sans-serif;
            font-size: 1.2rem;
            cursor: pointer;
            transition: all 0.3s;
            text-transform: uppercase;
            letter-spacing: 2px;
            margin-top: 1rem;
        }

        button.cyber-btn:hover {
            background: #0f0;
            color: #000;
            box-shadow: 0 0 20px #0f0;
        }
    </style>
</head>
<body class="h-screen w-screen flex flex-col items-center justify-center relative">

    <div class="cyber-grid"></div>
    <div class="scanlines"></div>

    <!-- Score HUD -->
    <div class="absolute top-4 left-4 z-20 text-green-400 text-xl md:text-2xl font-bold tracking-wider">
        SCORE: <span id="scoreVal">0</span>
    </div>
    <div class="absolute top-4 right-4 z-20 text-green-400 text-sm md:text-xl tracking-wider opacity-70">
        HIGH: <span id="highScoreVal">0</span>
    </div>

    <!-- Game Canvas -->
    <canvas id="gameCanvas" class="max-w-full max-h-full"></canvas>

    <!-- Start/Game Over Screen -->
    <div id="startScreen" class="ui-overlay active rounded-lg">
        <h1 class="text-4xl md:text-6xl mb-2 text-green-500 neon-text font-bold">NEON SNAKE</h1>
        <p class="text-gray-400 mb-6 text-sm md:text-base">USE ARROW KEYS OR SWIPE</p>
        <button class="cyber-btn" onclick="startGame()">INIT SYSTEM</button>
    </div>

    <div id="gameOverScreen" class="ui-overlay rounded-lg">
        <h1 class="text-red-500 text-4xl md:text-5xl mb-2 font-bold" style="text-shadow: 0 0 10px red;">CRITICAL FAILURE</h1>
        <p class="text-white mb-2 text-xl">SCORE: <span id="finalScore">0</span></p>
        <button class="cyber-btn" onclick="startGame()">REBOOT</button>
    </div>

    <script>
        const canvas = document.getElementById('gameCanvas');
        const ctx = canvas.getContext('2d');
        const scoreEl = document.getElementById('scoreVal');
        const highScoreEl = document.getElementById('highScoreVal');
        const finalScoreEl = document.getElementById('finalScore');
        const startScreen = document.getElementById('startScreen');
        const gameOverScreen = document.getElementById('gameOverScreen');

        // Game Config
        let gridSize = 20; // Size of one square
        let tileCountX = 20;
        let tileCountY = 20;
        let gameSpeed = 100; // lower is faster

        // Game State
        let snake = [];
        let food = { x: 10, y: 10 };
        let velocity = { x: 0, y: 0 };
        let score = 0;
        let highScore = localStorage.getItem('snakeHighScore') || 0;
        let gameInterval;
        let isGameRunning = false;

        // Audio Context (Simple Synth for effects)
        const audioCtx = new (window.AudioContext || window.webkitAudioContext)();

        function playTone(freq, type, duration) {
            if (audioCtx.state === 'suspended') audioCtx.resume();
            const osc = audioCtx.createOscillator();
            const gain = audioCtx.createGain();
            osc.type = type;
            osc.frequency.setValueAtTime(freq, audioCtx.currentTime);
            gain.gain.setValueAtTime(0.1, audioCtx.currentTime);
            gain.gain.exponentialRampToValueAtTime(0.01, audioCtx.currentTime + duration);
            osc.connect(gain);
            gain.connect(audioCtx.destination);
            osc.start();
            osc.stop(audioCtx.currentTime + duration);
        }

        // Initialization
        function resizeCanvas() {
            // Calculate available space (minus some padding)
            const maxWidth = window.innerWidth - 20;
            const maxHeight = window.innerHeight - 20;

            // Find the largest multiple of gridSize that fits
            const cols = Math.floor(maxWidth / gridSize);
            const rows = Math.floor(maxHeight / gridSize);

            // Limit max size for playability
            tileCountX = Math.min(cols, 40); 
            tileCountY = Math.min(rows, 40);

            canvas.width = tileCountX * gridSize;
            canvas.height = tileCountY * gridSize;
        }

        window.addEventListener('resize', () => {
            resizeCanvas();
            if(!isGameRunning) draw(); // Redraw if waiting
        });

        highScoreEl.innerText = highScore;
        resizeCanvas();

        function startGame() {
            startScreen.classList.remove('active');
            gameOverScreen.classList.remove('active');

            snake = [
                { x: 10, y: 10 },
                { x: 10, y: 11 },
                { x: 10, y: 12 }
            ];
            velocity = { x: 0, y: -1 }; // Start moving up
            score = 0;
            scoreEl.innerText = score;

            // Place initial food
            placeFood();

            if (gameInterval) clearInterval(gameInterval);
            isGameRunning = true;
            gameInterval = setInterval(gameLoop, gameSpeed);

            playTone(440, 'square', 0.1); // Start sound
        }

        function gameLoop() {
            update();
            draw();
        }

        function update() {
            // Move Snake
            const head = { x: snake[0].x + velocity.x, y: snake[0].y + velocity.y };

            // Wall Collision (Wrap around logic could go here, but let's do hard walls for classic feel)
            if (head.x < 0 || head.x >= tileCountX || head.y < 0 || head.y >= tileCountY) {
                gameOver();
                return;
            }

            // Self Collision
            for (let i = 0; i < snake.length; i++) {
                if (head.x === snake[i].x && head.y === snake[i].y) {
                    gameOver();
                    return;
                }
            }

            snake.unshift(head); // Add new head

            // Food Collision
            if (head.x === food.x && head.y === food.y) {
                score += 10;
                scoreEl.innerText = score;
                playTone(600 + (score * 2), 'sine', 0.1); // Pickup sound
                placeFood();
                // Speed up slightly every 50 points
                if (score % 50 === 0 && gameSpeed > 50) {
                     clearInterval(gameInterval);
                     gameSpeed -= 5;
                     gameInterval = setInterval(gameLoop, gameSpeed);
                }
            } else {
                snake.pop(); // Remove tail if no food eaten
            }
        }

        function draw() {
            // Clear
            ctx.fillStyle = '#050505';
            ctx.fillRect(0, 0, canvas.width, canvas.height);

            // Draw Grid (Subtle)
            ctx.strokeStyle = 'rgba(0, 255, 65, 0.1)';
            ctx.lineWidth = 0.5;
            for(let x=0; x<=canvas.width; x+=gridSize) {
                ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, canvas.height); ctx.stroke();
            }
            for(let y=0; y<=canvas.height; y+=gridSize) {
                ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(canvas.width, y); ctx.stroke();
            }

            // Draw Food
            ctx.shadowBlur = 15;
            ctx.shadowColor = '#ff00ff';
            ctx.fillStyle = '#ff00ff';
            // Make food a circle
            ctx.beginPath();
            ctx.arc(
                food.x * gridSize + gridSize/2, 
                food.y * gridSize + gridSize/2, 
                gridSize/2 - 2, 
                0, Math.PI * 2
            );
            ctx.fill();

            // Draw Snake
            ctx.shadowBlur = 10;
            ctx.shadowColor = '#39ff14';
            ctx.fillStyle = '#39ff14';

            snake.forEach((part, index) => {
                // Head is slightly different
                if (index === 0) {
                    ctx.fillStyle = '#ccffcc'; 
                } else {
                    ctx.fillStyle = '#39ff14';
                }
                ctx.fillRect(part.x * gridSize + 1, part.y * gridSize + 1, gridSize - 2, gridSize - 2);
            });

            // Reset shadow
            ctx.shadowBlur = 0;
        }

        function placeFood() {
            // Random position ensuring not on snake body
            let valid = false;
            while (!valid) {
                food.x = Math.floor(Math.random() * tileCountX);
                food.y = Math.floor(Math.random() * tileCountY);

                valid = true;
                for (let part of snake) {
                    if (part.x === food.x && part.y === food.y) {
                        valid = false;
                        break;
                    }
                }
            }
        }

        function gameOver() {
            isGameRunning = false;
            clearInterval(gameInterval);
            playTone(150, 'sawtooth', 0.5); // Crash sound

            if (score > highScore) {
                highScore = score;
                localStorage.setItem('snakeHighScore', highScore);
                highScoreEl.innerText = highScore;
            }

            finalScoreEl.innerText = score;
            gameOverScreen.classList.add('active');
        }

        // --- Input Handling ---

        // Keyboard
        document.addEventListener('keydown', keyDownEvent);

        function keyDownEvent(e) {
            // Prevent scrolling with arrow keys
            if(["ArrowUp","ArrowDown","ArrowLeft","ArrowRight"].indexOf(e.code) > -1) {
                e.preventDefault();
            }

            if (!isGameRunning) return;

            switch (e.keyCode) {
                case 37: // Left
                    if (velocity.x !== 1) { velocity.x = -1; velocity.y = 0; }
                    break;
                case 38: // Up
                    if (velocity.y !== 1) { velocity.x = 0; velocity.y = -1; }
                    break;
                case 39: // Right
                    if (velocity.x !== -1) { velocity.x = 1; velocity.y = 0; }
                    break;
                case 40: // Down
                    if (velocity.y !== -1) { velocity.x = 0; velocity.y = 1; }
                    break;
            }
        }

        // Touch / Swipe Logic
        let touchStartX = 0;
        let touchStartY = 0;

        document.addEventListener('touchstart', function(e) {
            touchStartX = e.changedTouches[0].screenX;
            touchStartY = e.changedTouches[0].screenY;
        }, false);

        document.addEventListener('touchmove', function(e){
             e.preventDefault(); // Stop scrolling while swiping
        }, { passive: false });

        document.addEventListener('touchend', function(e) {
            if (!isGameRunning) return;

            let touchEndX = e.changedTouches[0].screenX;
            let touchEndY = e.changedTouches[0].screenY;

            handleSwipe(touchStartX, touchStartY, touchEndX, touchEndY);
        }, false);

        function handleSwipe(startX, startY, endX, endY) {
            let diffX = endX - startX;
            let diffY = endY - startY;

            if (Math.abs(diffX) > Math.abs(diffY)) {
                // Horizontal Swipe
                if (diffX > 0) { // Right
                    if (velocity.x !== -1) { velocity.x = 1; velocity.y = 0; }
                } else { // Left
                    if (velocity.x !== 1) { velocity.x = -1; velocity.y = 0; }
                }
            } else {
                // Vertical Swipe
                if (diffY > 0) { // Down
                    if (velocity.y !== -1) { velocity.x = 0; velocity.y = 1; }
                } else { // Up
                    if (velocity.y !== 1) { velocity.x = 0; velocity.y = -1; }
                }
            }
        }

        // Initial draw to show grid
        draw();
    </script>
</body>
</html>𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯  
⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨  
∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖  
⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞  
✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈  
⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺  
♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉  
⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓  
⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡  
⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗  
✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢  
◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶  
◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎  
ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈  
✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ  
ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦  
Ϟ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾ  
⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ

<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>Cyberpunk Neon Snake</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700&display=swap');

        body {
            background-color: #050505;
            color: #e0e0e0;
            font-family: 'Orbitron', sans-serif;
            overflow: hidden; /* Prevent scrolling */
            touch-action: none; /* Prevent pull-to-refresh on mobile */
        }

        /* Cyberpunk Background Grid Effect */
        .cyber-grid {
            background-image: 
                linear-gradient(rgba(0, 255, 65, 0.03) 1px, transparent 1px),
                linear-gradient(90deg, rgba(0, 255, 65, 0.03) 1px, transparent 1px);
            background-size: 20px 20px;
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            z-index: -1;
        }

        /* CRT Scanline Effect */
        .scanlines {
            background: linear-gradient(
                to bottom,
                rgba(255,255,255,0),
                rgba(255,255,255,0) 50%,
                rgba(0,0,0,0.1) 50%,
                rgba(0,0,0,0.1)
            );
            background-size: 100% 4px;
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            pointer-events: none;
            z-index: 10;
        }

        #gameCanvas {
            box-shadow: 0 0 20px rgba(0, 255, 65, 0.2);
            border: 2px solid #333;
            background-color: rgba(10, 10, 12, 0.9);
        }

        .neon-text {
            text-shadow: 0 0 5px #0f0, 0 0 10px #0f0, 0 0 20px #0f0;
        }

        .ui-overlay {
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            text-align: center;
            background: rgba(0, 0, 0, 0.85);
            padding: 2rem;
            border: 1px solid #0f0;
            box-shadow: 0 0 15px rgba(0, 255, 0, 0.3);
            backdrop-filter: blur(5px);
            z-index: 20;
            display: none; /* Hidden by default */
            min-width: 300px;
        }

        .ui-overlay.active {
            display: block;
        }

        button.cyber-btn {
            background: transparent;
            border: 1px solid #0f0;
            color: #0f0;
            padding: 10px 20px;
            font-family: 'Orbitron', sans-serif;
            font-size: 1.2rem;
            cursor: pointer;
            transition: all 0.3s;
            text-transform: uppercase;
            letter-spacing: 2px;
            margin-top: 1rem;
        }

        button.cyber-btn:hover {
            background: #0f0;
            color: #000;
            box-shadow: 0 0 20px #0f0;
        }
    </style>
</head>
<body class="h-screen w-screen flex flex-col items-center justify-center relative">

    <div class="cyber-grid"></div>
    <div class="scanlines"></div>

    <!-- Score HUD -->
    <div class="absolute top-4 left-4 z-20 text-green-400 text-xl md:text-2xl font-bold tracking-wider">
        SCORE: <span id="scoreVal">0</span>
    </div>
    <div class="absolute top-4 right-4 z-20 text-green-400 text-sm md:text-xl tracking-wider opacity-70">
        HIGH: <span id="highScoreVal">0</span>
    </div>

    <!-- Game Canvas -->
    <canvas id="gameCanvas" class="max-w-full max-h-full"></canvas>

    <!-- Start/Game Over Screen -->
    <div id="startScreen" class="ui-overlay active rounded-lg">
        <h1 class="text-4xl md:text-6xl mb-2 text-green-500 neon-text font-bold">NEON SNAKE</h1>
        <p class="text-gray-400 mb-6 text-sm md:text-base">USE ARROW KEYS OR SWIPE</p>
        <button class="cyber-btn" onclick="startGame()">INIT SYSTEM</button>
    </div>

    <div id="gameOverScreen" class="ui-overlay rounded-lg">
        <h1 class="text-red-500 text-4xl md:text-5xl mb-2 font-bold" style="text-shadow: 0 0 10px red;">CRITICAL FAILURE</h1>
        <p class="text-white mb-2 text-xl">SCORE: <span id="finalScore">0</span></p>
        <button class="cyber-btn" onclick="startGame()">REBOOT</button>
    </div>

    <script>
        const canvas = document.getElementById('gameCanvas');
        const ctx = canvas.getContext('2d');
        const scoreEl = document.getElementById('scoreVal');
        const highScoreEl = document.getElementById('highScoreVal');
        const finalScoreEl = document.getElementById('finalScore');
        const startScreen = document.getElementById('startScreen');
        const gameOverScreen = document.getElementById('gameOverScreen');

        // Game Config
        let gridSize = 20; // Size of one square
        let tileCountX = 20;
        let tileCountY = 20;
        let gameSpeed = 100; // lower is faster

        // Game State
        let snake = [];
        let food = { x: 10, y: 10 };
        let velocity = { x: 0, y: 0 };
        let score = 0;
        let highScore = localStorage.getItem('snakeHighScore') || 0;
        let gameInterval;
        let isGameRunning = false;

        // Audio Context (Simple Synth for effects)
        const audioCtx = new (window.AudioContext || window.webkitAudioContext)();

        function playTone(freq, type, duration) {
            if (audioCtx.state === 'suspended') audioCtx.resume();
            const osc = audioCtx.createOscillator();
            const gain = audioCtx.createGain();
            osc.type = type;
            osc.frequency.setValueAtTime(freq, audioCtx.currentTime);
            gain.gain.setValueAtTime(0.1, audioCtx.currentTime);
            gain.gain.exponentialRampToValueAtTime(0.01, audioCtx.currentTime + duration);
            osc.connect(gain);
            gain.connect(audioCtx.destination);
            osc.start();
            osc.stop(audioCtx.currentTime + duration);
        }

        // Initialization
        function resizeCanvas() {
            // Calculate available space (minus some padding)
            const maxWidth = window.innerWidth - 20;
            const maxHeight = window.innerHeight - 20;

            // Find the largest multiple of gridSize that fits
            const cols = Math.floor(maxWidth / gridSize);
            const rows = Math.floor(maxHeight / gridSize);

            // Limit max size for playability
            tileCountX = Math.min(cols, 40); 
            tileCountY = Math.min(rows, 40);

            canvas.width = tileCountX * gridSize;
            canvas.height = tileCountY * gridSize;
        }

        window.addEventListener('resize', () => {
            resizeCanvas();
            if(!isGameRunning) draw(); // Redraw if waiting
        });

        highScoreEl.innerText = highScore;
        resizeCanvas();

        function startGame() {
            startScreen.classList.remove('active');
            gameOverScreen.classList.remove('active');

            snake = [
                { x: 10, y: 10 },
                { x: 10, y: 11 },
                { x: 10, y: 12 }
            ];
            velocity = { x: 0, y: -1 }; // Start moving up
            score = 0;
            scoreEl.innerText = score;

            // Place initial food
            placeFood();

            if (gameInterval) clearInterval(gameInterval);
            isGameRunning = true;
            gameInterval = setInterval(gameLoop, gameSpeed);

            playTone(440, 'square', 0.1); // Start sound
        }

        function gameLoop() {
            update();
            draw();
        }

        function update() {
            // Move Snake
            const head = { x: snake[0].x + velocity.x, y: snake[0].y + velocity.y };

            // Wall Collision (Wrap around logic could go here, but let's do hard walls for classic feel)
            if (head.x < 0 || head.x >= tileCountX || head.y < 0 || head.y >= tileCountY) {
                gameOver();
                return;
            }

            // Self Collision
            for (let i = 0; i < snake.length; i++) {
                if (head.x === snake[i].x && head.y === snake[i].y) {
                    gameOver();
                    return;
                }
            }

            snake.unshift(head); // Add new head

            // Food Collision
            if (head.x === food.x && head.y === food.y) {
                score += 10;
                scoreEl.innerText = score;
                playTone(600 + (score * 2), 'sine', 0.1); // Pickup sound
                placeFood();
                // Speed up slightly every 50 points
                if (score % 50 === 0 && gameSpeed > 50) {
                     clearInterval(gameInterval);
                     gameSpeed -= 5;
                     gameInterval = setInterval(gameLoop, gameSpeed);
                }
            } else {
                snake.pop(); // Remove tail if no food eaten
            }
        }

        function draw() {
            // Clear
            ctx.fillStyle = '#050505';
            ctx.fillRect(0, 0, canvas.width, canvas.height);

            // Draw Grid (Subtle)
            ctx.strokeStyle = 'rgba(0, 255, 65, 0.1)';
            ctx.lineWidth = 0.5;
            for(let x=0; x<=canvas.width; x+=gridSize) {
                ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, canvas.height); ctx.stroke();
            }
            for(let y=0; y<=canvas.height; y+=gridSize) {
                ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(canvas.width, y); ctx.stroke();
            }

            // Draw Food
            ctx.shadowBlur = 15;
            ctx.shadowColor = '#ff00ff';
            ctx.fillStyle = '#ff00ff';
            // Make food a circle
            ctx.beginPath();
            ctx.arc(
                food.x * gridSize + gridSize/2, 
                food.y * gridSize + gridSize/2, 
                gridSize/2 - 2, 
                0, Math.PI * 2
            );
            ctx.fill();

            // Draw Snake
            ctx.shadowBlur = 10;
            ctx.shadowColor = '#39ff14';
            ctx.fillStyle = '#39ff14';

            snake.forEach((part, index) => {
                // Head is slightly different
                if (index === 0) {
                    ctx.fillStyle = '#ccffcc'; 
                } else {
                    ctx.fillStyle = '#39ff14';
                }
                ctx.fillRect(part.x * gridSize + 1, part.y * gridSize + 1, gridSize - 2, gridSize - 2);
            });

            // Reset shadow
            ctx.shadowBlur = 0;
        }

        function placeFood() {
            // Random position ensuring not on snake body
            let valid = false;
            while (!valid) {
                food.x = Math.floor(Math.random() * tileCountX);
                food.y = Math.floor(Math.random() * tileCountY);

                valid = true;
                for (let part of snake) {
                    if (part.x === food.x && part.y === food.y) {
                        valid = false;
                        break;
                    }
                }
            }
        }

        function gameOver() {
            isGameRunning = false;
            clearInterval(gameInterval);
            playTone(150, 'sawtooth', 0.5); // Crash sound

            if (score > highScore) {
                highScore = score;
                localStorage.setItem('snakeHighScore', highScore);
                highScoreEl.innerText = highScore;
            }

            finalScoreEl.innerText = score;
            gameOverScreen.classList.add('active');
        }

        // --- Input Handling ---

        // Keyboard
        document.addEventListener('keydown', keyDownEvent);

        function keyDownEvent(e) {
            // Prevent scrolling with arrow keys
            if(["ArrowUp","ArrowDown","ArrowLeft","ArrowRight"].indexOf(e.code) > -1) {
                e.preventDefault();
            }

            if (!isGameRunning) return;

            switch (e.keyCode) {
                case 37: // Left
                    if (velocity.x !== 1) { velocity.x = -1; velocity.y = 0; }
                    break;
                case 38: // Up
                    if (velocity.y !== 1) { velocity.x = 0; velocity.y = -1; }
                    break;
                case 39: // Right
                    if (velocity.x !== -1) { velocity.x = 1; velocity.y = 0; }
                    break;
                case 40: // Down
                    if (velocity.y !== -1) { velocity.x = 0; velocity.y = 1; }
                    break;
            }
        }

        // Touch / Swipe Logic
        let touchStartX = 0;
        let touchStartY = 0;

        document.addEventListener('touchstart', function(e) {
            touchStartX = e.changedTouches[0].screenX;
            touchStartY = e.changedTouches[0].screenY;
        }, false);

        document.addEventListener('touchmove', function(e){
             e.preventDefault(); // Stop scrolling while swiping
        }, { passive: false });

        document.addEventListener('touchend', function(e) {
            if (!isGameRunning) return;

            let touchEndX = e.changedTouches[0].screenX;
            let touchEndY = e.changedTouches[0].screenY;

            handleSwipe(touchStartX, touchStartY, touchEndX, touchEndY);
        }, false);

        function handleSwipe(startX, startY, endX, endY) {
            let diffX = endX - startX;
            let diffY = endY - startY;

            if (Math.abs(diffX) > Math.abs(diffY)) {
                // Horizontal Swipe
                if (diffX > 0) { // Right
                    if (velocity.x !== -1) { velocity.x = 1; velocity.y = 0; }
                } else { // Left
                    if (velocity.x !== 1) { velocity.x = -1; velocity.y = 0; }
                }
            } else {
                // Vertical Swipe
                if (diffY > 0) { // Down
                    if (velocity.y !== -1) { velocity.x = 0; velocity.y = 1; }
                } else { // Up
                    if (velocity.y !== 1) { velocity.x = 0; velocity.y = -1; }
                }
            }
        }

        // Initial draw to show grid
        draw();
    </script>
</body>
</html>𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯  
⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨  
∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖  
⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞  
✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈  
⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺  
♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉  
⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓  
⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡  
⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗  
✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢  
◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶  
◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎  
ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈  
✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ  
ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦  
Ϟ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾ  
⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯  
⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨  
∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖  
⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞  
✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈  
⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺  
♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉  
⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓  
⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡  
⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗  
✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢  
◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶  
◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎  
ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈  
✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ  
ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦  
Ϟ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾ  
⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ

<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>Cyberpunk Neon Snake</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700&display=swap');

        body {
            background-color: #050505;
            color: #e0e0e0;
            font-family: 'Orbitron', sans-serif;
            overflow: hidden; /* Prevent scrolling */
            touch-action: none; /* Prevent pull-to-refresh on mobile */
        }

        /* Cyberpunk Background Grid Effect */
        .cyber-grid {
            background-image: 
                linear-gradient(rgba(0, 255, 65, 0.03) 1px, transparent 1px),
                linear-gradient(90deg, rgba(0, 255, 65, 0.03) 1px, transparent 1px);
            background-size: 20px 20px;
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            z-index: -1;
        }

        /* CRT Scanline Effect */
        .scanlines {
            background: linear-gradient(
                to bottom,
                rgba(255,255,255,0),
                rgba(255,255,255,0) 50%,
                rgba(0,0,0,0.1) 50%,
                rgba(0,0,0,0.1)
            );
            background-size: 100% 4px;
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            pointer-events: none;
            z-index: 10;
        }

        #gameCanvas {
            box-shadow: 0 0 20px rgba(0, 255, 65, 0.2);
            border: 2px solid #333;
            background-color: rgba(10, 10, 12, 0.9);
        }

        .neon-text {
            text-shadow: 0 0 5px #0f0, 0 0 10px #0f0, 0 0 20px #0f0;
        }

        .ui-overlay {
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            text-align: center;
            background: rgba(0, 0, 0, 0.85);
            padding: 2rem;
            border: 1px solid #0f0;
            box-shadow: 0 0 15px rgba(0, 255, 0, 0.3);
            backdrop-filter: blur(5px);
            z-index: 20;
            display: none; /* Hidden by default */
            min-width: 300px;
        }

        .ui-overlay.active {
            display: block;
        }

        button.cyber-btn {
            background: transparent;
            border: 1px solid #0f0;
            color: #0f0;
            padding: 10px 20px;
            font-family: 'Orbitron', sans-serif;
            font-size: 1.2rem;
            cursor: pointer;
            transition: all 0.3s;
            text-transform: uppercase;
            letter-spacing: 2px;
            margin-top: 1rem;
        }

        button.cyber-btn:hover {
            background: #0f0;
            color: #000;
            box-shadow: 0 0 20px #0f0;
        }
    </style>
</head>
<body class="h-screen w-screen flex flex-col items-center justify-center relative">

    <div class="cyber-grid"></div>
    <div class="scanlines"></div>

    <!-- Score HUD -->
    <div class="absolute top-4 left-4 z-20 text-green-400 text-xl md:text-2xl font-bold tracking-wider">
        SCORE: <span id="scoreVal">0</span>
    </div>
    <div class="absolute top-4 right-4 z-20 text-green-400 text-sm md:text-xl tracking-wider opacity-70">
        HIGH: <span id="highScoreVal">0</span>
    </div>

    <!-- Game Canvas -->
    <canvas id="gameCanvas" class="max-w-full max-h-full"></canvas>

    <!-- Start/Game Over Screen -->
    <div id="startScreen" class="ui-overlay active rounded-lg">
        <h1 class="text-4xl md:text-6xl mb-2 text-green-500 neon-text font-bold">NEON SNAKE</h1>
        <p class="text-gray-400 mb-6 text-sm md:text-base">USE ARROW KEYS OR SWIPE</p>
        <button class="cyber-btn" onclick="startGame()">INIT SYSTEM</button>
    </div>

    <div id="gameOverScreen" class="ui-overlay rounded-lg">
        <h1 class="text-red-500 text-4xl md:text-5xl mb-2 font-bold" style="text-shadow: 0 0 10px red;">CRITICAL FAILURE</h1>
        <p class="text-white mb-2 text-xl">SCORE: <span id="finalScore">0</span></p>
        <button class="cyber-btn" onclick="startGame()">REBOOT</button>
    </div>

    <script>
        const canvas = document.getElementById('gameCanvas');
        const ctx = canvas.getContext('2d');
        const scoreEl = document.getElementById('scoreVal');
        const highScoreEl = document.getElementById('highScoreVal');
        const finalScoreEl = document.getElementById('finalScore');
        const startScreen = document.getElementById('startScreen');
        const gameOverScreen = document.getElementById('gameOverScreen');

        // Game Config
        let gridSize = 20; // Size of one square
        let tileCountX = 20;
        let tileCountY = 20;
        let gameSpeed = 100; // lower is faster

        // Game State
        let snake = [];
        let food = { x: 10, y: 10 };
        let velocity = { x: 0, y: 0 };
        let score = 0;
        let highScore = localStorage.getItem('snakeHighScore') || 0;
        let gameInterval;
        let isGameRunning = false;

        // Audio Context (Simple Synth for effects)
        const audioCtx = new (window.AudioContext || window.webkitAudioContext)();

        function playTone(freq, type, duration) {
            if (audioCtx.state === 'suspended') audioCtx.resume();
            const osc = audioCtx.createOscillator();
            const gain = audioCtx.createGain();
            osc.type = type;
            osc.frequency.setValueAtTime(freq, audioCtx.currentTime);
            gain.gain.setValueAtTime(0.1, audioCtx.currentTime);
            gain.gain.exponentialRampToValueAtTime(0.01, audioCtx.currentTime + duration);
            osc.connect(gain);
            gain.connect(audioCtx.destination);
            osc.start();
            osc.stop(audioCtx.currentTime + duration);
        }

        // Initialization
        function resizeCanvas() {
            // Calculate available space (minus some padding)
            const maxWidth = window.innerWidth - 20;
            const maxHeight = window.innerHeight - 20;

            // Find the largest multiple of gridSize that fits
            const cols = Math.floor(maxWidth / gridSize);
            const rows = Math.floor(maxHeight / gridSize);

            // Limit max size for playability
            tileCountX = Math.min(cols, 40); 
            tileCountY = Math.min(rows, 40);

            canvas.width = tileCountX * gridSize;
            canvas.height = tileCountY * gridSize;
        }

        window.addEventListener('resize', () => {
            resizeCanvas();
            if(!isGameRunning) draw(); // Redraw if waiting
        });

        highScoreEl.innerText = highScore;
        resizeCanvas();

        function startGame() {
            startScreen.classList.remove('active');
            gameOverScreen.classList.remove('active');

            snake = [
                { x: 10, y: 10 },
                { x: 10, y: 11 },
                { x: 10, y: 12 }
            ];
            velocity = { x: 0, y: -1 }; // Start moving up
            score = 0;
            scoreEl.innerText = score;

            // Place initial food
            placeFood();

            if (gameInterval) clearInterval(gameInterval);
            isGameRunning = true;
            gameInterval = setInterval(gameLoop, gameSpeed);

            playTone(440, 'square', 0.1); // Start sound
        }

        function gameLoop() {
            update();
            draw();
        }

        function update() {
            // Move Snake
            const head = { x: snake[0].x + velocity.x, y: snake[0].y + velocity.y };

            // Wall Collision (Wrap around logic could go here, but let's do hard walls for classic feel)
            if (head.x < 0 || head.x >= tileCountX || head.y < 0 || head.y >= tileCountY) {
                gameOver();
                return;
            }

            // Self Collision
            for (let i = 0; i < snake.length; i++) {
                if (head.x === snake[i].x && head.y === snake[i].y) {
                    gameOver();
                    return;
                }
            }

            snake.unshift(head); // Add new head

            // Food Collision
            if (head.x === food.x && head.y === food.y) {
                score += 10;
                scoreEl.innerText = score;
                playTone(600 + (score * 2), 'sine', 0.1); // Pickup sound
                placeFood();
                // Speed up slightly every 50 points
                if (score % 50 === 0 && gameSpeed > 50) {
                     clearInterval(gameInterval);
                     gameSpeed -= 5;
                     gameInterval = setInterval(gameLoop, gameSpeed);
                }
            } else {
                snake.pop(); // Remove tail if no food eaten
            }
        }

        function draw() {
            // Clear
            ctx.fillStyle = '#050505';
            ctx.fillRect(0, 0, canvas.width, canvas.height);

            // Draw Grid (Subtle)
            ctx.strokeStyle = 'rgba(0, 255, 65, 0.1)';
            ctx.lineWidth = 0.5;
            for(let x=0; x<=canvas.width; x+=gridSize) {
                ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, canvas.height); ctx.stroke();
            }
            for(let y=0; y<=canvas.height; y+=gridSize) {
                ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(canvas.width, y); ctx.stroke();
            }

            // Draw Food
            ctx.shadowBlur = 15;
            ctx.shadowColor = '#ff00ff';
            ctx.fillStyle = '#ff00ff';
            // Make food a circle
            ctx.beginPath();
            ctx.arc(
                food.x * gridSize + gridSize/2, 
                food.y * gridSize + gridSize/2, 
                gridSize/2 - 2, 
                0, Math.PI * 2
            );
            ctx.fill();

            // Draw Snake
            ctx.shadowBlur = 10;
            ctx.shadowColor = '#39ff14';
            ctx.fillStyle = '#39ff14';

            snake.forEach((part, index) => {
                // Head is slightly different
                if (index === 0) {
                    ctx.fillStyle = '#ccffcc'; 
                } else {
                    ctx.fillStyle = '#39ff14';
                }
                ctx.fillRect(part.x * gridSize + 1, part.y * gridSize + 1, gridSize - 2, gridSize - 2);
            });

            // Reset shadow
            ctx.shadowBlur = 0;
        }

        function placeFood() {
            // Random position ensuring not on snake body
            let valid = false;
            while (!valid) {
                food.x = Math.floor(Math.random() * tileCountX);
                food.y = Math.floor(Math.random() * tileCountY);

                valid = true;
                for (let part of snake) {
                    if (part.x === food.x && part.y === food.y) {
                        valid = false;
                        break;
                    }
                }
            }
        }

        function gameOver() {
            isGameRunning = false;
            clearInterval(gameInterval);
            playTone(150, 'sawtooth', 0.5); // Crash sound

            if (score > highScore) {
                highScore = score;
                localStorage.setItem('snakeHighScore', highScore);
                highScoreEl.innerText = highScore;
            }

            finalScoreEl.innerText = score;
            gameOverScreen.classList.add('active');
        }

        // --- Input Handling ---

        // Keyboard
        document.addEventListener('keydown', keyDownEvent);

        function keyDownEvent(e) {
            // Prevent scrolling with arrow keys
            if(["ArrowUp","ArrowDown","ArrowLeft","ArrowRight"].indexOf(e.code) > -1) {
                e.preventDefault();
            }

            if (!isGameRunning) return;

            switch (e.keyCode) {
                case 37: // Left
                    if (velocity.x !== 1) { velocity.x = -1; velocity.y = 0; }
                    break;
                case 38: // Up
                    if (velocity.y !== 1) { velocity.x = 0; velocity.y = -1; }
                    break;
                case 39: // Right
                    if (velocity.x !== -1) { velocity.x = 1; velocity.y = 0; }
                    break;
                case 40: // Down
                    if (velocity.y !== -1) { velocity.x = 0; velocity.y = 1; }
                    break;
            }
        }

        // Touch / Swipe Logic
        let touchStartX = 0;
        let touchStartY = 0;

        document.addEventListener('touchstart', function(e) {
            touchStartX = e.changedTouches[0].screenX;
            touchStartY = e.changedTouches[0].screenY;
        }, false);

        document.addEventListener('touchmove', function(e){
             e.preventDefault(); // Stop scrolling while swiping
        }, { passive: false });

        document.addEventListener('touchend', function(e) {
            if (!isGameRunning) return;

            let touchEndX = e.changedTouches[0].screenX;
            let touchEndY = e.changedTouches[0].screenY;

            handleSwipe(touchStartX, touchStartY, touchEndX, touchEndY);
        }, false);

        function handleSwipe(startX, startY, endX, endY) {
            let diffX = endX - startX;
            let diffY = endY - startY;

            if (Math.abs(diffX) > Math.abs(diffY)) {
                // Horizontal Swipe
                if (diffX > 0) { // Right
                    if (velocity.x !== -1) { velocity.x = 1; velocity.y = 0; }
                } else { // Left
                    if (velocity.x !== 1) { velocity.x = -1; velocity.y = 0; }
                }
            } else {
                // Vertical Swipe
                if (diffY > 0) { // Down
                    if (velocity.y !== -1) { velocity.x = 0; velocity.y = 1; }
                } else { // Up
                    if (velocity.y !== 1) { velocity.x = 0; velocity.y = -1; }
                }
            }
        }

        // Initial draw to show grid
        draw();
    </script>
</body>𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯  
⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨  
∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖  
⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞  
✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈  
⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺  
♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉  
⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓  
⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡  
⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗  
✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢  
◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶  
◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎  
ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈  
✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ  
ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦  
Ϟ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾ  
⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ

<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>Cyberpunk Neon Snake</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700&display=swap');

        body {
            background-color: #050505;
            color: #e0e0e0;
            font-family: 'Orbitron', sans-serif;
            overflow: hidden; /* Prevent scrolling */
            touch-action: none; /* Prevent pull-to-refresh on mobile */
        }

        /* Cyberpunk Background Grid Effect */
        .cyber-grid {
            background-image: 
                linear-gradient(rgba(0, 255, 65, 0.03) 1px, transparent 1px),
                linear-gradient(90deg, rgba(0, 255, 65, 0.03) 1px, transparent 1px);
            background-size: 20px 20px;
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            z-index: -1;
        }

        /* CRT Scanline Effect */
        .scanlines {
            background: linear-gradient(
                to bottom,
                rgba(255,255,255,0),
                rgba(255,255,255,0) 50%,
                rgba(0,0,0,0.1) 50%,
                rgba(0,0,0,0.1)
            );
            background-size: 100% 4px;
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            pointer-events: none;
            z-index: 10;
        }

        #gameCanvas {
            box-shadow: 0 0 20px rgba(0, 255, 65, 0.2);
            border: 2px solid #333;
            background-color: rgba(10, 10, 12, 0.9);
        }

        .neon-text {
            text-shadow: 0 0 5px #0f0, 0 0 10px #0f0, 0 0 20px #0f0;
        }

        .ui-overlay {
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            text-align: center;
            background: rgba(0, 0, 0, 0.85);
            padding: 2rem;
            border: 1px solid #0f0;
            box-shadow: 0 0 15px rgba(0, 255, 0, 0.3);
            backdrop-filter: blur(5px);
            z-index: 20;
            display: none; /* Hidden by default */
            min-width: 300px;
        }

        .ui-overlay.active {
            display: block;
        }

        button.cyber-btn {
            background: transparent;
            border: 1px solid #0f0;
            color: #0f0;
            padding: 10px 20px;
            font-family: 'Orbitron', sans-serif;
            font-size: 1.2rem;
            cursor: pointer;
            transition: all 0.3s;
            text-transform: uppercase;
            letter-spacing: 2px;
            margin-top: 1rem;
        }

        button.cyber-btn:hover {
            background: #0f0;
            color: #000;
            box-shadow: 0 0 20px #0f0;
        }
    </style>
</head>
<body class="h-screen w-screen flex flex-col items-center justify-center relative">

    <div class="cyber-grid"></div>
    <div class="scanlines"></div>

    <!-- Score HUD -->
    <div class="absolute top-4 left-4 z-20 text-green-400 text-xl md:text-2xl font-bold tracking-wider">
        SCORE: <span id="scoreVal">0</span>
    </div>
    <div class="absolute top-4 right-4 z-20 text-green-400 text-sm md:text-xl tracking-wider opacity-70">
        HIGH: <span id="highScoreVal">0</span>
    </div>

    <!-- Game Canvas -->
    <canvas id="gameCanvas" class="max-w-full max-h-full"></canvas>

    <!-- Start/Game Over Screen -->
    <div id="startScreen" class="ui-overlay active rounded-lg">
        <h1 class="text-4xl md:text-6xl mb-2 text-green-500 neon-text font-bold">NEON SNAKE</h1>
        <p class="text-gray-400 mb-6 text-sm md:text-base">USE ARROW KEYS OR SWIPE</p>
        <button class="cyber-btn" onclick="startGame()">INIT SYSTEM</button>
    </div>

    <div id="gameOverScreen" class="ui-overlay rounded-lg">
        <h1 class="text-red-500 text-4xl md:text-5xl mb-2 font-bold" style="text-shadow: 0 0 10px red;">CRITICAL FAILURE</h1>
        <p class="text-white mb-2 text-xl">SCORE: <span id="finalScore">0</span></p>
        <button class="cyber-btn" onclick="startGame()">REBOOT</button>
    </div>

    <script>
        const canvas = document.getElementById('gameCanvas');
        const ctx = canvas.getContext('2d');
        const scoreEl = document.getElementById('scoreVal');
        const highScoreEl = document.getElementById('highScoreVal');
        const finalScoreEl = document.getElementById('finalScore');
        const startScreen = document.getElementById('startScreen');
        const gameOverScreen = document.getElementById('gameOverScreen');

        // Game Config
        let gridSize = 20; // Size of one square
        let tileCountX = 20;
        let tileCountY = 20;
        let gameSpeed = 100; // lower is faster

        // Game State
        let snake = [];
        let food = { x: 10, y: 10 };
        let velocity = { x: 0, y: 0 };
        let score = 0;
        let highScore = localStorage.getItem('snakeHighScore') || 0;
        let gameInterval;
        let isGameRunning = false;

        // Audio Context (Simple Synth for effects)
        const audioCtx = new (window.AudioContext || window.webkitAudioContext)();

        function playTone(freq, type, duration) {
            if (audioCtx.state === 'suspended') audioCtx.resume();
            const osc = audioCtx.createOscillator();
            const gain = audioCtx.createGain();
            osc.type = type;
            osc.frequency.setValueAtTime(freq, audioCtx.currentTime);
            gain.gain.setValueAtTime(0.1, audioCtx.currentTime);
            gain.gain.exponentialRampToValueAtTime(0.01, audioCtx.currentTime + duration);
            osc.connect(gain);
            gain.connect(audioCtx.destination);
            osc.start();
            osc.stop(audioCtx.currentTime + duration);
        }

        // Initialization
        function resizeCanvas() {
            // Calculate available space (minus some padding)
            const maxWidth = window.innerWidth - 20;
            const maxHeight = window.innerHeight - 20;

            // Find the largest multiple of gridSize that fits
            const cols = Math.floor(maxWidth / gridSize);
            const rows = Math.floor(maxHeight / gridSize);

            // Limit max size for playability
            tileCountX = Math.min(cols, 40); 
            tileCountY = Math.min(rows, 40);

            canvas.width = tileCountX * gridSize;
            canvas.height = tileCountY * gridSize;
        }

        window.addEventListener('resize', () => {
            resizeCanvas();
            if(!isGameRunning) draw(); // Redraw if waiting
        });

        highScoreEl.innerText = highScore;
        resizeCanvas();

        function startGame() {
            startScreen.classList.remove('active');
            gameOverScreen.classList.remove('active');

            snake = [
                { x: 10, y: 10 },
                { x: 10, y: 11 },
                { x: 10, y: 12 }
            ];
            velocity = { x: 0, y: -1 }; // Start moving up
            score = 0;
            scoreEl.innerText = score;

            // Place initial food
            placeFood();

            if (gameInterval) clearInterval(gameInterval);
            isGameRunning = true;
            gameInterval = setInterval(gameLoop, gameSpeed);

            playTone(440, 'square', 0.1); // Start sound
        }

        function gameLoop() {
            update();
            draw();
        }

        function update() {
            // Move Snake
            const head = { x: snake[0].x + velocity.x, y: snake[0].y + velocity.y };

            // Wall Collision (Wrap around logic could go here, but let's do hard walls for classic feel)
            if (head.x < 0 || head.x >= tileCountX || head.y < 0 || head.y >= tileCountY) {
                gameOver();
                return;
            }

            // Self Collision
            for (let i = 0; i < snake.length; i++) {
                if (head.x === snake[i].x && head.y === snake[i].y) {
                    gameOver();
                    return;
                }
            }

            snake.unshift(head); // Add new head

            // Food Collision
            if (head.x === food.x && head.y === food.y) {
                score += 10;
                scoreEl.innerText = score;
                playTone(600 + (score * 2), 'sine', 0.1); // Pickup sound
                placeFood();
                // Speed up slightly every 50 points
                if (score % 50 === 0 && gameSpeed > 50) {
                     clearInterval(gameInterval);
                     gameSpeed -= 5;
                     gameInterval = setInterval(gameLoop, gameSpeed);
                }
            } else {
                snake.pop(); // Remove tail if no food eaten
            }
        }

        function draw() {
            // Clear
            ctx.fillStyle = '#050505';
            ctx.fillRect(0, 0, canvas.width, canvas.height);

            // Draw Grid (Subtle)
            ctx.strokeStyle = 'rgba(0, 255, 65, 0.1)';
            ctx.lineWidth = 0.5;
            for(let x=0; x<=canvas.width; x+=gridSize) {
                ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, canvas.height); ctx.stroke();
            }
            for(let y=0; y<=canvas.height; y+=gridSize) {
                ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(canvas.width, y); ctx.stroke();
            }

            // Draw Food
            ctx.shadowBlur = 15;
            ctx.shadowColor = '#ff00ff';
            ctx.fillStyle = '#ff00ff';
            // Make food a circle
            ctx.beginPath();
            ctx.arc(
                food.x * gridSize + gridSize/2, 
                food.y * gridSize + gridSize/2, 
                gridSize/2 - 2, 
                0, Math.PI * 2
            );
            ctx.fill();

            // Draw Snake
            ctx.shadowBlur = 10;
            ctx.shadowColor = '#39ff14';
            ctx.fillStyle = '#39ff14';

            snake.forEach((part, index) => {
                // Head is slightly different
                if (index === 0) {
                    ctx.fillStyle = '#ccffcc'; 
                } else {
                    ctx.fillStyle = '#39ff14';
                }
                ctx.fillRect(part.x * gridSize + 1, part.y * gridSize + 1, gridSize - 2, gridSize - 2);
            });

            // Reset shadow
            ctx.shadowBlur = 0;
        }

        function placeFood() {
            // Random position ensuring not on snake body
            let valid = false;
            while (!valid) {
                food.x = Math.floor(Math.random() * tileCountX);
                food.y = Math.floor(Math.random() * tileCountY);

                valid = true;
                for (let part of snake) {
                    if (part.x === food.x && part.y === food.y) {
                        valid = false;
                        break;
                    }
                }
            }
        }

        function gameOver() {
            isGameRunning = false;
            clearInterval(gameInterval);
            playTone(150, 'sawtooth', 0.5); // Crash sound

            if (score > highScore) {
                highScore = score;
                localStorage.setItem('snakeHighScore', highScore);
                highScoreEl.innerText = highScore;
            }

            finalScoreEl.innerText = score;
            gameOverScreen.classList.add('active');
        }

        // --- Input Handling ---

        // Keyboard
        document.addEventListener('keydown', keyDownEvent);

        function keyDownEvent(e) {
            // Prevent scrolling with arrow keys
            if(["ArrowUp","ArrowDown","ArrowLeft","ArrowRight"].indexOf(e.code) > -1) {
                e.preventDefault();
            }

            if (!isGameRunning) return;

            switch (e.keyCode) {
                case 37: // Left
                    if (velocity.x !== 1) { velocity.x = -1; velocity.y = 0; }
                    break;
                case 38: // Up
                    if (velocity.y !== 1) { velocity.x = 0; velocity.y = -1; }
                    break;
                case 39: // Right
                    if (velocity.x !== -1) { velocity.x = 1; velocity.y = 0; }
                    break;
                case 40: // Down
                    if (velocity.y !== -1) { velocity.x = 0; velocity.y = 1; }
                    break;
            }
        }

        // Touch / Swipe Logic
        let touchStartX = 0;
        let touchStartY = 0;

        document.addEventListener('touchstart', function(e) {
            touchStartX = e.changedTouches[0].screenX;
            touchStartY = e.changedTouches[0].screenY;
        }, false);

        document.addEventListener('touchmove', function(e){
             e.preventDefault(); // Stop scrolling while swiping
        }, { passive: false });

        document.addEventListener('touchend', function(e) {
            if (!isGameRunning) return;

            let touchEndX = e.changedTouches[0].screenX;
            let touchEndY = e.changedTouches[0].screenY;

            handleSwipe(touchStartX, touchStartY, touchEndX, touchEndY);
        }, false);

        function handleSwipe(startX, startY, endX, endY) {
            let diffX = endX - startX;
            let diffY = endY - startY;

            if (Math.abs(diffX) > Math.abs(diffY)) {
                // Horizontal Swipe
                if (diffX > 0) { // Right
                    if (velocity.x !== -1) { velocity.x = 1; velocity.y = 0; }
                } else { // Left
                    if (velocity.x !== 1) { velocity.x = -1; velocity.y = 0; }
                }
            } else {
                // Vertical Swipe
                if (diffY > 0) { // Down
                    if (velocity.y !== -1) { velocity.x = 0; velocity.y = 1; }
                } else { // Up
                    if (velocity.y !== 1) { velocity.x = 0; velocity.y = -1; }
                }
            }
        }

        // Initial draw to show grid
        draw();
    </script>
</body>
</html>𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯  
⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨  
∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖  
⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞  
✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈  
⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺  
♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉  
⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓  
⧗⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡  
⟢✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗  
✶◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢  
◎◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶  
◈ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎  
ꗃ✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈  
✦ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ  
ᚾϞ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦  
Ϟ⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾ  
⚯𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ

<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>Cyberpunk Neon Snake</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700&display=swap');

        body {
            background-color: #050505;
            color: #e0e0e0;
            font-family: 'Orbitron', sans-serif;
            overflow: hidden; /* Prevent scrolling */
            touch-action: none; /* Prevent pull-to-refresh on mobile */
        }

        /* Cyberpunk Background Grid Effect */
        .cyber-grid {
            background-image: 
                linear-gradient(rgba(0, 255, 65, 0.03) 1px, transparent 1px),
                linear-gradient(90deg, rgba(0, 255, 65, 0.03) 1px, transparent 1px);
            background-size: 20px 20px;
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            z-index: -1;
        }

        /* CRT Scanline Effect */
        .scanlines {
            background: linear-gradient(
                to bottom,
                rgba(255,255,255,0),
                rgba(255,255,255,0) 50%,
                rgba(0,0,0,0.1) 50%,
                rgba(0,0,0,0.1)
            );
            background-size: 100% 4px;
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            pointer-events: none;
            z-index: 10;
        }

        #gameCanvas {
            box-shadow: 0 0 20px rgba(0, 255, 65, 0.2);
            border: 2px solid #333;
            background-color: rgba(10, 10, 12, 0.9);
        }

        .neon-text {
            text-shadow: 0 0 5px #0f0, 0 0 10px #0f0, 0 0 20px #0f0;
        }

        .ui-overlay {
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            text-align: center;
            background: rgba(0, 0, 0, 0.85);
            padding: 2rem;
            border: 1px solid #0f0;
            box-shadow: 0 0 15px rgba(0, 255, 0, 0.3);
            backdrop-filter: blur(5px);
            z-index: 20;
            display: none; /* Hidden by default */
            min-width: 300px;
        }

        .ui-overlay.active {
            display: block;
        }

        button.cyber-btn {
            background: transparent;
            border: 1px solid #0f0;
            color: #0f0;
            padding: 10px 20px;
            font-family: 'Orbitron', sans-serif;
            font-size: 1.2rem;
            cursor: pointer;
            transition: all 0.3s;
            text-transform: uppercase;
            letter-spacing: 2px;
            margin-top: 1rem;
        }

        button.cyber-btn:hover {
            background: #0f0;
            color: #000;
            box-shadow: 0 0 20px #0f0;
        }
    </style>
</head>
<body class="h-screen w-screen flex flex-col items-center justify-center relative">

    <div class="cyber-grid"></div>
    <div class="scanlines"></div>

    <!-- Score HUD -->
    <div class="absolute top-4 left-4 z-20 text-green-400 text-xl md:text-2xl font-bold tracking-wider">
        SCORE: <span id="scoreVal">0</span>
    </div>
    <div class="absolute top-4 right-4 z-20 text-green-400 text-sm md:text-xl tracking-wider opacity-70">
        HIGH: <span id="highScoreVal">0</span>
    </div>

    <!-- Game Canvas -->
    <canvas id="gameCanvas" class="max-w-full max-h-full"></canvas>

    <!-- Start/Game Over Screen -->
    <div id="startScreen" class="ui-overlay active rounded-lg">
        <h1 class="text-4xl md:text-6xl mb-2 text-green-500 neon-text font-bold">NEON SNAKE</h1>
        <p class="text-gray-400 mb-6 text-sm md:text-base">USE ARROW KEYS OR SWIPE</p>
        <button class="cyber-btn" onclick="startGame()">INIT SYSTEM</button>
    </div>

    <div id="gameOverScreen" class="ui-overlay rounded-lg">
        <h1 class="text-red-500 text-4xl md:text-5xl mb-2 font-bold" style="text-shadow: 0 0 10px red;">CRITICAL FAILURE</h1>
        <p class="text-white mb-2 text-xl">SCORE: <span id="finalScore">0</span></p>
        <button class="cyber-btn" onclick="startGame()">REBOOT</button>
    </div>

    <script>
        const canvas = document.getElementById('gameCanvas');
        const ctx = canvas.getContext('2d');
        const scoreEl = document.getElementById('scoreVal');
        const highScoreEl = document.getElementById('highScoreVal');
        const finalScoreEl = document.getElementById('finalScore');
        const st
</html>

## Gemini — 2025-11-22T00:09:49.507000+00:00

I've put together a research plan. If you need to update it in any way, let me know.

(1) Search for the specific sequence of Unicode symbols "𓀨⧖∞⧈✺⧉♓⟡⧗⟢✶◎◈ꗃ✦ᚾϞ⚯" to identify if it is a known cipher, encoded text, or specific cyberpunk artwork.

(2) Search for "Cyberpunk Neon Snake HTML5 game source code" to determine if the provided HTML structure is a known open-source template or a common tutorial project.

(3) Look up documentation for "Tailwind CSS CDN" and "Google Fonts Orbitron" to verify the syntax and validity of the external dependencies used in the  section.

(4) Research "HTML5 Canvas snake game game loop setInterval vs requestAnimationFrame" to evaluate the performance and fluidity of the provided game logic.

(5) Search for "Web Audio API oscillator types sawtooth square" to understand the specific sound synthesis parameters used in the `playTone` function for game effects.

(6) Find tutorials or documentation on "JavaScript touch swipe detection algorithm" to check the correctness and robustness of the `handleSwipe` and `touch` event listeners implemented in the code.

(7) Search for "CSS scanline and neon glow effects" to compare the implementation in the `<style>` block with best practices for retro-cyberpunk aesthetics.

