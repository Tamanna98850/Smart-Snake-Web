// ============================================================
// SMART SNAKE WEB GAME
// ============================================================


// ============================================================
// CANVAS
// ============================================================

const canvas = document.getElementById("gameCanvas");

const ctx = canvas.getContext("2d");


// ============================================================
// GAME SETTINGS
// ============================================================

const CELL_SIZE = 30;

const COLS = canvas.width / CELL_SIZE;

const ROWS = canvas.height / CELL_SIZE;


// ============================================================
// PLAYER
// ============================================================

const playerName =
    typeof PLAYER_NAME !== "undefined"
        ? PLAYER_NAME
        : "Player";


// ============================================================
// GAME VARIABLES
// ============================================================

let snake = [];

let food = {};

let obstacles = [];

let direction = {
    x: 1,
    y: 0
};

let nextDirection = {
    x: 1,
    y: 0
};

let score = 0;

let level = 1;

let foodCount = 0;

let combo = 0;

let gameOver = false;

let paused = false;

let gameStarted = true;

let startTime = Date.now();

let gameTimer;


// ============================================================
// DOM
// ============================================================

const scoreElement =
    document.getElementById("score");

const levelElement =
    document.getElementById("level");

const foodElement =
    document.getElementById("foodCount");

const comboElement =
    document.getElementById("combo");

const pauseButton =
    document.getElementById("pauseBtn");

const restartButton =
    document.getElementById("restartBtn");


// ============================================================
// INITIALIZE SNAKE
// ============================================================

function initializeSnake() {

    snake = [

        {
            x: 10,
            y: 10
        },

        {
            x: 9,
            y: 10
        },

        {
            x: 8,
            y: 10
        }

    ];

}


// ============================================================
// RANDOM POSITION
// ============================================================

function randomPosition() {

    return {

        x: Math.floor(
            Math.random() * COLS
        ),

        y: Math.floor(
            Math.random() * ROWS
        )

    };

}


// ============================================================
// CREATE FOOD
// ============================================================

function createFood() {

    let newFood;

    do {

        newFood = randomPosition();

    } while (

        snake.some(
            part =>
                part.x === newFood.x &&
                part.y === newFood.y
        )

    );

    food = newFood;

}


// ============================================================
// CREATE OBSTACLES
// ============================================================

function createObstacles() {

    obstacles = [];

    const obstacleCount =
        Math.min(
            4 + level,
            12
        );

    for (
        let i = 0;
        i < obstacleCount;
        i++
    ) {

        let obstacle;

        do {

            obstacle = randomPosition();

        } while (

            snake.some(
                part =>
                    part.x === obstacle.x &&
                    part.y === obstacle.y
            )

            ||

            (
                obstacle.x === food.x &&
                obstacle.y === food.y
            )

        );

        obstacles.push(obstacle);

    }

}


// ============================================================
// DRAW BACKGROUND
// ============================================================

function drawBackground() {

    ctx.fillStyle = "#08111f";

    ctx.fillRect(
        0,
        0,
        canvas.width,
        canvas.height
    );


    // Grid

    ctx.strokeStyle =
        "rgba(255,255,255,0.06)";

    ctx.lineWidth = 1;


    for (
        let x = 0;
        x <= canvas.width;
        x += CELL_SIZE
    ) {

        ctx.beginPath();

        ctx.moveTo(x, 0);

        ctx.lineTo(
            x,
            canvas.height
        );

        ctx.stroke();

    }


    for (
        let y = 0;
        y <= canvas.height;
        y += CELL_SIZE
    ) {

        ctx.beginPath();

        ctx.moveTo(0, y);

        ctx.lineTo(
            canvas.width,
            y
        );

        ctx.stroke();

    }

}


// ============================================================
// DRAW SNAKE
// ============================================================

function drawSnake() {

    snake.forEach(
        (part, index) => {

            const x =
                part.x * CELL_SIZE;

            const y =
                part.y * CELL_SIZE;


            if (index === 0) {

                // HEAD

                ctx.fillStyle =
                    "#00ff9d";

                ctx.shadowColor =
                    "#00ff9d";

                ctx.shadowBlur = 15;

            } else {

                // BODY

                ctx.fillStyle =
                    "#00c97b";

                ctx.shadowBlur = 0;

            }


            ctx.fillRect(
                x + 2,
                y + 2,
                CELL_SIZE - 4,
                CELL_SIZE - 4
            );

        }
    );


    ctx.shadowBlur = 0;

}


// ============================================================
// DRAW FOOD
// ============================================================

function drawFood() {

    const centerX =
        food.x * CELL_SIZE +
        CELL_SIZE / 2;

    const centerY =
        food.y * CELL_SIZE +
        CELL_SIZE / 2;


    ctx.beginPath();

    ctx.arc(
        centerX,
        centerY,
        9,
        0,
        Math.PI * 2
    );

    ctx.fillStyle = "#ff3b3b";

    ctx.shadowColor = "#ff3b3b";

    ctx.shadowBlur = 18;

    ctx.fill();

    ctx.shadowBlur = 0;

}


// ============================================================
// DRAW OBSTACLES
// ============================================================

function drawObstacles() {

    obstacles.forEach(
        obstacle => {

            const x =
                obstacle.x * CELL_SIZE;

            const y =
                obstacle.y * CELL_SIZE;


            ctx.fillStyle =
                "#6d3fd1";

            ctx.shadowColor =
                "#6d3fd1";

            ctx.shadowBlur = 10;


            ctx.fillRect(
                x + 3,
                y + 3,
                CELL_SIZE - 6,
                CELL_SIZE - 6
            );

        }
    );


    ctx.shadowBlur = 0;

}


// ============================================================
// DRAW
// ============================================================

function draw() {

    drawBackground();

    drawObstacles();

    drawFood();

    drawSnake();

}


// ============================================================
// MOVE SNAKE
// ============================================================

function moveSnake() {

    if (paused || gameOver) {
        return;
    }


    direction =
        nextDirection;


    const head = {
        x: snake[0].x + direction.x,
        y: snake[0].y + direction.y
    };


    // WALL COLLISION

    if (
        head.x < 0 ||
        head.x >= COLS ||
        head.y < 0 ||
        head.y >= ROWS
    ) {

        endGame();

        return;

    }


    // BODY COLLISION

    if (
        snake.some(
            part =>
                part.x === head.x &&
                part.y === head.y
        )
    ) {

        endGame();

        return;

    }


    // OBSTACLE COLLISION

    if (
        obstacles.some(
            obstacle =>
                obstacle.x === head.x &&
                obstacle.y === head.y
        )
    ) {

        endGame();

        return;

    }


    snake.unshift(head);


    // FOOD

    if (
        head.x === food.x &&
        head.y === food.y
    ) {

        eatFood();

    } else {

        snake.pop();

    }

}


// ============================================================
// EAT FOOD
// ============================================================

function eatFood() {

    score += 10;

    foodCount += 1;

    combo += 1;


    // Bonus combo

    if (combo >= 5) {

        score += 20;

    }


    // Level system

    level =
        Math.floor(
            foodCount / 5
        ) + 1;


    updateStats();


    createFood();


    createObstacles();

}


// ============================================================
// UPDATE STATS
// ============================================================

function updateStats() {

    scoreElement.textContent =
        score;

    levelElement.textContent =
        level;

    foodElement.textContent =
        foodCount;

    comboElement.textContent =
        combo;

}


// ============================================================
// GAME SPEED
// ============================================================

function getSpeed() {

    const baseSpeed = 160;

    const speedReduction =
        (level - 1) * 10;

    return Math.max(
        60,
        baseSpeed - speedReduction
    );

}


// ============================================================
// GAME LOOP
// ============================================================

function startGameLoop() {

    clearInterval(gameTimer);

    gameTimer = setInterval(
        () => {

            moveSnake();

            draw();

        },
        getSpeed()
    );

}


// ============================================================
// RESTART
// ============================================================

function restartGame() {

    clearInterval(gameTimer);


    score = 0;

    level = 1;

    foodCount = 0;

    combo = 0;

    gameOver = false;

    paused = false;


    direction = {
        x: 1,
        y: 0
    };


    nextDirection = {
        x: 1,
        y: 0
    };


    startTime =
        Date.now();


    initializeSnake();

    createFood();

    createObstacles();

    updateStats();

    draw();

    startGameLoop();

}


// ============================================================
// END GAME
// ============================================================

function endGame() {

    if (gameOver) {
        return;
    }


    gameOver = true;

    clearInterval(gameTimer);


    const duration =
        Math.floor(
            (Date.now() - startTime) / 1000
        );


    saveScore(duration);


    setTimeout(
        () => {

            alert(
                "GAME OVER!\n\n" +
                "Player: " +
                playerName +
                "\n" +
                "Score: " +
                score +
                "\n" +
                "Level: " +
                level
            );

            window.location.href =
                "/leaderboard";

        },
        200
    );

}


// ============================================================
// SAVE SCORE
// ============================================================

async function saveScore(duration) {

    try {

        const response =
            await fetch(
                "/api/save-score",
                {

                    method: "POST",

                    headers: {
                        "Content-Type":
                            "application/json"
                    },

                    body:
                        JSON.stringify({

                            player_name:
                                playerName,

                            score:
                                score,

                            level:
                                level,

                            food_eaten:
                                foodCount,

                            duration:
                                duration

                        })

                }
            );


        const data =
            await response.json();


        console.log(
            "Score response:",
            data
        );


    } catch (error) {

        console.error(
            "Score save error:",
            error
        );

    }

}


// ============================================================
// PAUSE
// ============================================================

function togglePause() {

    if (gameOver) {
        return;
    }


    paused =
        !paused;


    if (paused) {

        pauseButton.textContent =
            "▶ RESUME";

    } else {

        pauseButton.textContent =
            "⏸ PAUSE";

    }

}


// ============================================================
// KEYBOARD CONTROL
// ============================================================

document.addEventListener(
    "keydown",
    event => {

        const key =
            event.key.toLowerCase();


        // UP

        if (
            key === "arrowup" ||
            key === "w"
        ) {

            if (
                direction.y !== 1
            ) {

                nextDirection = {
                    x: 0,
                    y: -1
                };

            }

        }


        // DOWN

        if (
            key === "arrowdown" ||
            key === "s"
        ) {

            if (
                direction.y !== -1
            ) {

                nextDirection = {
                    x: 0,
                    y: 1
                };

            }

        }


        // LEFT

        if (
            key === "arrowleft" ||
            key === "a"
        ) {

            if (
                direction.x !== 1
            ) {

                nextDirection = {
                    x: -1,
                    y: 0
                };

            }

        }


        // RIGHT

        if (
            key === "arrowright" ||
            key === "d"
        ) {

            if (
                direction.x !== -1
            ) {

                nextDirection = {
                    x: 1,
                    y: 0
                };

            }

        }


        // SPACE = PAUSE

        if (key === " ") {

            togglePause();

        }

    }
);


// ============================================================
// BUTTON EVENTS
// ============================================================

pauseButton.addEventListener(
    "click",
    togglePause
);


restartButton.addEventListener(
    "click",
    restartGame
);


// ============================================================
// START
// ============================================================

restartGame();