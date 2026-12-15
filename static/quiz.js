
let questions = [];
let currentQuestion = 0;
let score = 0;
let timeLeft = 15;
let timerInterval;
let playerName = "";
let answered = false;

async function startQuiz() {
    playerName = document.getElementById("player-name").value.trim();

    if (!playerName) {
        alert("Please enter your name!");
        return;
    }

    try {
        const response = await fetch("/api/quiz/questions");
        questions = await response.json();

        if (!response.ok || questions.length === 0) {
            alert("Questions load nahi ho paaye.");
            return;
        }

        currentQuestion = 0;
        score = 0;

        document.getElementById("start-screen").style.display = "none";
        document.getElementById("quiz-screen").style.display = "block";
        document.getElementById("result-screen").style.display = "none";

        showQuestion();

    } catch (error) {
        alert("Server error! Please try again.");
    }
}

function showQuestion() {
    clearInterval(timerInterval);
    answered = false;

    const q = questions[currentQuestion];

    document.getElementById("question-number").innerText =
        `Question ${currentQuestion + 1}/${questions.length}`;

    document.getElementById("score").innerText = `Score: ${score}`;

    document.getElementById("question").innerText = q.question;
    document.getElementById("hint").innerText = "💡 Hint: " + (q.hint || "");

    document.getElementById("feedback").innerText = "";
    document.getElementById("next-btn").style.display = "none";
    document.getElementById("submit-btn").style.display = "block";

    const optionsArea = document.getElementById("options");
    const answerArea = document.getElementById("answer-area");

    optionsArea.innerHTML = "";
    answerArea.innerHTML = "";

    if (q.answer_type === "mcq") {
        const options = [
            q.option_a,
            q.option_b,
            q.option_c,
            q.option_d
        ];

        options.forEach(option => {
            const button = document.createElement("button");
            button.className = "quiz-option";
            button.innerText = option;

            button.onclick = () => {
                if (answered) return;

                document.querySelectorAll(".quiz-option").forEach(btn => {
                    btn.classList.remove("selected");
                });

                button.classList.add("selected");
                answerArea.dataset.answer = option;
            };

            optionsArea.appendChild(button);
        });

    } else {
        const input = document.createElement("input");
        input.type = "text";
        input.id = "typed-answer";
        input.placeholder = "Type your answer here...";
        answerArea.appendChild(input);
    }

    timeLeft = 15;
    document.getElementById("timer").innerText = "⏱ " + timeLeft;

    timerInterval = setInterval(() => {
        timeLeft--;
        document.getElementById("timer").innerText = "⏱ " + timeLeft;

        if (timeLeft <= 0) {
            clearInterval(timerInterval);
            submitAnswer(true);
        }
    }, 1000);
}

async function submitAnswer(timeUp = false) {
    if (answered) return;

    const q = questions[currentQuestion];

    let answer = "";

    if (q.answer_type === "mcq") {
        answer = document.getElementById("answer-area").dataset.answer || "";
    } else {
        answer = document.getElementById("typed-answer").value.trim();
    }

    if (!answer && !timeUp) {
        alert("Please select or enter an answer!");
        return;
    }

    answered = true;
    clearInterval(timerInterval);

    try {
        const response = await fetch("/api/quiz/answer", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                question_id: q.id,
                answer: answer || "__TIME_UP__"
            })
        });

        const result = await response.json();

        if (result.correct) {
            score += result.points;
            document.getElementById("feedback").innerText =
                "✅ Correct Answer! +10 Points";
        } else {
            document.getElementById("feedback").innerText =
                "❌ Wrong Answer! Correct answer: " +
                result.correct_answer;
        }

        document.getElementById("score").innerText = "Score: " + score;

    } catch (error) {
        document.getElementById("feedback").innerText =
            "Server error while checking answer.";
    }

    document.getElementById("submit-btn").style.display = "none";
    document.getElementById("next-btn").style.display = "block";
}

async function nextQuestion() {
    currentQuestion++;

    if (currentQuestion < questions.length) {
        showQuestion();
    } else {
        await finishQuiz();
    }
}

async function finishQuiz() {
    clearInterval(timerInterval);

    document.getElementById("quiz-screen").style.display = "none";
    document.getElementById("result-screen").style.display = "block";

    document.getElementById("final-score").innerText =
        `${playerName}, Your Score: ${score}/${questions.length * 10}`;

    try {
        await fetch("/api/quiz/score", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                player_name: playerName,
                score: score,
                total_questions: questions.length
            })
        });
    } catch (error) {
        console.error("Score save failed", error);
    }

    loadLeaderboard();
}

async function loadLeaderboard() {
    try {
        const response = await fetch("/api/quiz/leaderboard");
        const players = await response.json();

        const list = document.getElementById("leaderboard-list");
        list.innerHTML = "";

        players.forEach(player => {
            const li = document.createElement("li");
            li.innerText = `${player.player_name} - ${player.score} Points`;
            list.appendChild(li);
        });
    } catch (error) {
        console.error("Leaderboard load failed", error);
    }
}

loadLeaderboard();
