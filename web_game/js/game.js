const CLASS_LABELS = {
  estavel: 'ESTÁVEL',
  limitrofe: 'LIMÍTROFE',
  instavel: 'INSTÁVEL',
};

const EXPLANATIONS = {
  estavel: 'Os sítios permanecem próximos do padrão ideal, com pequenos deslocamentos e pouca variação de raio.',
  limitrofe: 'Há desvio visível, mas a organização geral ainda permanece próxima da estabilidade.',
  instavel: 'Há deslocamentos fortes e perda da organização visual esperada, com ruptura clara do padrão.',
};

const GAME_CONFIG = {
  training: { showScore: false },
  challenge: {
    defaultTimes: [120, 300],
    customMin: 30,
    customMax: 1800,
  },
};

const gameState = {
  mode: null,
  questionQueue: [],
  currentQuestion: null,
  currentIndex: 0,
  selectedAnswer: null,
  answerLocked: false,
  trainingComplete: false,
  score: 0,
  totalAnswered: 0,
  correctAnswers: 0,
  wrongAnswers: 0,
  timeLimit: 0,
  timeRemaining: 0,
  timerId: null,
  gameActive: false,
};

const app = document.getElementById('app');

function shuffle(items) {
  const copy = [...items];
  for (let i = copy.length - 1; i > 0; i -= 1) {
    const j = Math.floor(Math.random() * (i + 1));
    [copy[i], copy[j]] = [copy[j], copy[i]];
  }
  return copy;
}

function safeText(value) {
  return value ?? '';
}

function formatTime(totalSeconds) {
  const minutes = Math.floor(totalSeconds / 60);
  const seconds = totalSeconds % 60;
  return `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`;
}

function getBestScore(key) {
  try {
    const value = Number(localStorage.getItem(key) || 0);
    return Number.isFinite(value) ? value : 0;
  } catch {
    return 0;
  }
}

function setBestScore(key, value) {
  try {
    localStorage.setItem(key, String(value));
  } catch {
    // Ignore storage failures.
  }
}

function getAccuracy() {
  if (!gameState.totalAnswered) return 0;
  return (gameState.correctAnswers / gameState.totalAnswered) * 100;
}

function renderMenu() {
  app.innerHTML = `
    <section class="menu-screen card">
      <div class="menu-intro">
        <p>Observe as estruturas. Classifique corretamente. Descubra se você consegue reconhecer os padrões de estabilidade.</p>
      </div>

      <div class="mode-grid">
        <button class="mode-card" data-mode="training">
          <h2>🎓 Treinamento</h2>
          <p>Aprenda sem pressão. Receba explicações detalhadas após cada resposta.</p>
        </button>

        <button class="mode-card" data-mode="challenge">
          <h2>⚡ Desafio</h2>
          <p>Acerte o máximo antes do tempo acabar e tente bater o recorde.</p>
        </button>
      </div>
    </section>
  `;

  document.querySelectorAll('[data-mode]').forEach((button) => {
    button.addEventListener('click', () => {
      const mode = button.dataset.mode;
      if (mode === 'training') {
        startTraining();
      } else {
        showChallengeMenu();
      }
    });
  });
}

function showChallengeMenu() {
  app.innerHTML = `
    <section class="training-screen card">
      <div class="panel-header">
        <h2 class="header-title">DESAFIO CONTRA O TEMPO</h2>
        <button class="secondary-btn" data-action="back-menu">← Voltar</button>
      </div>

      <div class="mode-grid">
        <button class="mode-card" data-challenge-time="120">
          <h2>2 MINUTOS</h2>
        </button>
        <button class="mode-card" data-challenge-time="300">
          <h2>5 MINUTOS</h2>
        </button>
        <button class="mode-card" data-challenge-time="custom">
          <h2>PERSONALIZADO</h2>
        </button>
      </div>
    </section>
  `;

  document.querySelector('[data-action="back-menu"]').addEventListener('click', renderMenu);
  document.querySelectorAll('[data-challenge-time]').forEach((button) => {
    button.addEventListener('click', () => {
      const value = button.dataset.challengeTime;
      if (value === 'custom') {
        showCustomChallenge();
      } else {
        startTimedChallenge(Number(value));
      }
    });
  });
}

function showCustomChallenge() {
  app.innerHTML = `
    <section class="training-screen card">
      <div class="panel-header">
        <h2 class="header-title">TEMPO PERSONALIZADO</h2>
        <button class="secondary-btn" data-action="back-menu">← Voltar</button>
      </div>

      <div class="custom-form">
        <div>
          <label for="custom-time">Tempo em segundos</label>
          <input id="custom-time" type="number" min="30" max="1800" step="30" value="180" />
        </div>

        <div class="quick-time">
          <button class="secondary-btn" data-quick-time="30">30 s</button>
          <button class="secondary-btn" data-quick-time="60">1 min</button>
          <button class="secondary-btn" data-quick-time="120">2 min</button>
          <button class="secondary-btn" data-quick-time="300">5 min</button>
          <button class="secondary-btn" data-quick-time="600">10 min</button>
        </div>

        <button class="primary-btn" data-action="start-custom">COMEÇAR</button>
      </div>
    </section>
  `;

  document.querySelector('[data-action="back-menu"]').addEventListener('click', showChallengeMenu);
  document.querySelector('[data-action="start-custom"]').addEventListener('click', () => {
    const input = document.getElementById('custom-time');
    const seconds = Number(input.value);
    const minSeconds = GAME_CONFIG.challenge.customMin;
    const maxSeconds = GAME_CONFIG.challenge.customMax;
    const validSeconds = Math.min(Math.max(seconds, minSeconds), maxSeconds);
    startTimedChallenge(validSeconds);
  });

  document.querySelectorAll('[data-quick-time]').forEach((button) => {
    button.addEventListener('click', () => {
      const input = document.getElementById('custom-time');
      input.value = button.dataset.quickTime;
    });
  });
}

function startTraining() {
  gameState.mode = 'training';
  gameState.questionQueue = shuffle(QUESTION_DATA || []);
  gameState.currentIndex = 0;
  gameState.selectedAnswer = null;
  gameState.answerLocked = false;
  gameState.trainingComplete = false;
  gameState.score = 0;
  gameState.totalAnswered = 0;
  gameState.correctAnswers = 0;
  gameState.wrongAnswers = 0;
  loadQuestion();
}

function startTimedChallenge(seconds) {
  const safeSeconds = Math.max(30, Number(seconds) || 120);
  gameState.mode = 'challenge';
  gameState.timeLimit = safeSeconds;
  gameState.timeRemaining = safeSeconds;
  gameState.questionQueue = shuffle(QUESTION_DATA || []);
  gameState.currentIndex = 0;
  gameState.selectedAnswer = null;
  gameState.answerLocked = false;
  gameState.gameActive = true;
  gameState.score = 0;
  gameState.totalAnswered = 0;
  gameState.correctAnswers = 0;
  gameState.wrongAnswers = 0;
  startTimer();
  loadQuestion();
}

function startTimer() {
  if (gameState.timerId) clearInterval(gameState.timerId);
  gameState.timerId = setInterval(() => {
    if (gameState.mode !== 'challenge' || !gameState.gameActive) return;

    gameState.timeRemaining = Math.max(0, gameState.timeRemaining - 1);
    updateChallengeUi();

    if (gameState.timeRemaining <= 0) {
      finishChallenge();
    }
  }, 1000);
}

function loadQuestion() {
  if (gameState.mode === 'training') {
    if (!gameState.questionQueue.length) {
      renderTrainingComplete();
      return;
    }
    gameState.currentQuestion = gameState.questionQueue.shift();
    gameState.selectedAnswer = null;
    gameState.answerLocked = false;
    renderTrainingScreen();
    return;
  }

  if (gameState.mode === 'challenge') {
    if (!gameState.questionQueue.length) {
      gameState.questionQueue = shuffle(QUESTION_DATA || []);
    }
    if (!gameState.questionQueue.length) {
      finishChallenge();
      return;
    }
    gameState.currentQuestion = gameState.questionQueue.shift();
    gameState.selectedAnswer = null;
    gameState.answerLocked = false;
    renderChallengeScreen();
  }
}

function renderTrainingScreen() {
  const question = gameState.currentQuestion;
  if (!question) return;

  app.innerHTML = `
    <section class="training-screen card">
      <div class="panel-header">
        <h2 class="header-title">TREINAMENTO</h2>
        <button class="secondary-btn" data-action="back-menu">← Menu</button>
      </div>

      <div class="question-layout">
        <div class="image-panel">
          <img class="question-image" src="${question.image}" alt="Estrutura cristalina a ser classificada" />
        </div>

        <div class="answer-panel">
          <h3>Qual é a classificação?</h3>
          <div class="answer-buttons">
            ${Object.entries(CLASS_LABELS).map(([value, label]) => `
              <button class="choice-btn ${gameState.selectedAnswer === value ? 'selected' : ''}" data-answer="${value}">
                ${label}
              </button>
            `).join('')}
          </div>

          <button class="primary-btn" data-action="submit-training" ${!gameState.selectedAnswer ? 'disabled' : ''}>Confirmar</button>
        </div>
      </div>
    </section>
  `;

  document.querySelector('[data-action="back-menu"]').addEventListener('click', renderMenu);
  document.querySelector('[data-action="submit-training"]').addEventListener('click', submitTrainingAnswer);
  document.querySelectorAll('[data-answer]').forEach((button) => {
    button.addEventListener('click', () => {
      gameState.selectedAnswer = button.dataset.answer;
      renderTrainingScreen();
    });
  });

  document.addEventListener('keydown', handleTrainingHotkeys);
}

function handleTrainingHotkeys(event) {
  if (gameState.mode !== 'training' || gameState.answerLocked) return;
  const keyMap = { '1': 'estavel', '2': 'limitrofe', '3': 'instavel' };
  const choice = keyMap[event.key];
  if (!choice) return;
  event.preventDefault();
  gameState.selectedAnswer = choice;
  renderTrainingScreen();
}

function submitTrainingAnswer() {
  if (!gameState.currentQuestion || !gameState.selectedAnswer || gameState.answerLocked) return;
  gameState.answerLocked = true;
  const { answer, label } = gameState.currentQuestion;
  const isCorrect = gameState.selectedAnswer === answer;
  const feedbackClass = isCorrect ? 'success' : 'error';
  const title = isCorrect ? '✓ CORRETO!' : '✗ TENTE NOVAMENTE!';
  const correctName = CLASS_LABELS[answer] || 'NÃO DEFINIDA';
  const explanation = EXPLANATIONS[answer] || 'A classificação correta foi registrada.';

  app.innerHTML = `
    <section class="training-screen card">
      <div class="panel-header">
        <h2 class="header-title">FEEDBACK</h2>
        <button class="secondary-btn" data-action="back-menu">← Menu</button>
      </div>

      <div class="question-layout">
        <div class="image-panel">
          <img class="question-image" src="${gameState.currentQuestion.image}" alt="Estrutura cristalina classificada" />
        </div>

        <div class="answer-panel">
          <div class="feedback-box ${feedbackClass}">
            <h4>${title}</h4>
            <p><strong>${correctName}</strong></p>
            <p>${explanation}</p>
            ${!isCorrect ? '<p>Resposta correta: <strong>' + correctName + '</strong></p>' : ''}
          </div>
          <button class="primary-btn" data-action="next-training">Próxima estrutura →</button>
        </div>
      </div>
    </section>
  `;

  document.querySelector('[data-action="back-menu"]').addEventListener('click', renderMenu);
  document.querySelector('[data-action="next-training"]').addEventListener('click', () => {
    gameState.answerLocked = false;
    loadQuestion();
  });
}

function renderTrainingComplete() {
  app.innerHTML = `
    <section class="end-training-screen card">
      <div class="result-card">
        <h2>Treinamento concluído</h2>
        <p>Você terminou esta sequência. Agora você já pode tentar o desafio contra o tempo.</p>
        <div class="actions">
          <button class="primary-btn" data-action="repeat-training">Jogar novamente</button>
          <button class="secondary-btn" data-action="to-challenge">Desafio</button>
        </div>
      </div>
    </section>
  `;

  document.querySelector('[data-action="repeat-training"]').addEventListener('click', startTraining);
  document.querySelector('[data-action="to-challenge"]').addEventListener('click', showChallengeMenu);
}

function renderChallengeHeader() {
  const score = gameState.correctAnswers;
  const analyzed = gameState.totalAnswered;
  const html = `
    <div class="panel-header">
      <h2 class="header-title">DESAFIO</h2>
      <div class="header-meta">
        <div class="pill"><span>TEMPO</span> <strong class="js-time-value ${gameState.timeRemaining <= 10 ? 'timer-urgent' : ''}">${formatTime(gameState.timeRemaining)}</strong></div>
        <div class="pill success">✓ ${score}</div>
        <div class="pill">Analisadas: ${analyzed}</div>
      </div>
    </div>
  `;
  return html;
}

function updateChallengeUi() {
  const timerValue = document.querySelector('.js-time-value');
  if (timerValue) {
    timerValue.textContent = formatTime(gameState.timeRemaining);
    timerValue.classList.toggle('timer-urgent', gameState.timeRemaining <= 10);
  }

  const statValues = document.querySelectorAll('.stat-value');
  if (statValues.length >= 3) {
    statValues[0].textContent = formatTime(gameState.timeRemaining);
    statValues[1].textContent = String(gameState.correctAnswers);
    statValues[2].textContent = String(gameState.totalAnswered);
    statValues[0].classList.toggle('timer-urgent', gameState.timeRemaining <= 10);
  }
}

function renderChallengeScreen() {
  const question = gameState.currentQuestion;
  if (!question) return;

  app.innerHTML = `
    <section class="challenge-screen card">
      ${renderChallengeHeader()}

      <div class="challenge-stats">
        <div class="stat-box">
          <span class="stat-label">Tempo</span>
          <span class="stat-value ${gameState.timeRemaining <= 10 ? 'timer-urgent' : ''}">${formatTime(gameState.timeRemaining)}</span>
        </div>
        <div class="stat-box">
          <span class="stat-label">Acertos</span>
          <span class="stat-value">${gameState.correctAnswers}</span>
        </div>
        <div class="stat-box">
          <span class="stat-label">Analisadas</span>
          <span class="stat-value">${gameState.totalAnswered}</span>
        </div>
      </div>

      <div class="question-layout">
        <div class="image-panel">
          <img class="question-image" src="${question.image}" alt="Estrutura cristalina para classificação rápida" />
        </div>

        <div class="answer-panel">
          <h3>Qual é a classificação?</h3>
          <div class="answer-buttons">
            ${Object.entries(CLASS_LABELS).map(([value, label]) => `
              <button class="choice-btn" data-answer="${value}">${label}</button>
            `).join('')}
          </div>
        </div>
      </div>
    </section>
  `;

  document.querySelectorAll('[data-answer]').forEach((button) => {
    button.addEventListener('click', () => {
      if (gameState.answerLocked || !gameState.gameActive || gameState.timeRemaining <= 0) return;
      registerTimedAnswer(button.dataset.answer);
    });
  });

  document.addEventListener('keydown', handleChallengeHotkeys);
}

function handleChallengeHotkeys(event) {
  if (gameState.mode !== 'challenge' || !gameState.gameActive || gameState.answerLocked) return;
  const keyMap = { '1': 'estavel', '2': 'limitrofe', '3': 'instavel' };
  const choice = keyMap[event.key];
  if (!choice) return;
  event.preventDefault();
  registerTimedAnswer(choice);
}

function registerTimedAnswer(value) {
  if (!gameState.currentQuestion || gameState.answerLocked || !gameState.gameActive) return;
  if (gameState.timeRemaining <= 0) {
    finishChallenge();
    return;
  }

  const correct = value === gameState.currentQuestion.answer;
  gameState.totalAnswered += 1;
  if (correct) {
    gameState.correctAnswers += 1;
  } else {
    gameState.wrongAnswers += 1;
  }

  gameState.answerLocked = true;
  const resultText = correct ? '✓' : '✗';
  const resultClass = correct ? 'success' : 'error';

  app.innerHTML = `
    <section class="challenge-screen card">
      ${renderChallengeHeader()}

      <div class="question-layout">
        <div class="image-panel">
          <img class="question-image" src="${gameState.currentQuestion.image}" alt="Estrutura cristalina analisada" />
        </div>

        <div class="answer-panel">
          <div class="feedback-box ${resultClass}">
            <h4>${resultText}</h4>
            <p>${correct ? 'Resposta correta.' : `Resposta correta: ${CLASS_LABELS[gameState.currentQuestion.answer]}`}</p>
          </div>
        </div>
      </div>
    </section>
  `;

  setTimeout(() => {
    gameState.answerLocked = false;
    if (gameState.gameActive && gameState.timeRemaining > 0) {
      loadQuestion();
    }
  }, 500);
}

function finishChallenge() {
  if (gameState.timerId) clearInterval(gameState.timerId);
  gameState.gameActive = false;
  const accuracy = getAccuracy();
  const bestKey = gameState.timeLimit === 120 ? 'bestScore2min' : gameState.timeLimit === 300 ? 'bestScore5min' : 'bestScoreCustom';
  const currentBest = getBestScore(bestKey);
  const isNewRecord = gameState.correctAnswers > currentBest;
  if (isNewRecord) {
    setBestScore(bestKey, gameState.correctAnswers);
    if (gameState.timeLimit !== 120 && gameState.timeLimit !== 300) {
      setBestScore('bestScoreCustomTime', gameState.timeLimit);
    }
  }

  app.innerHTML = `
    <section class="result-screen card">
      <div class="result-card">
        <h2>⏱ TEMPO ESGOTADO!</h2>
        <div class="result-grid">
          <div class="result-row">
            <strong>Acertos</strong>
            <span>${gameState.correctAnswers}</span>
          </div>
          <div class="result-row">
            <strong>Estruturas</strong>
            <span>${gameState.totalAnswered}</span>
          </div>
          <div class="result-row">
            <strong>Erros</strong>
            <span>${gameState.wrongAnswers}</span>
          </div>
          <div class="result-row">
            <strong>Precisão</strong>
            <span>${accuracy.toFixed(1)}%</span>
          </div>
        </div>

        <p>${performanceMessage(accuracy)}</p>
        <div class="result-row">
          <strong>Tempo</strong>
          <span>${formatTime(gameState.timeLimit)}</span>
        </div>

        ${isNewRecord ? '<p><strong>NOVO RECORDE!</strong></p>' : ''}

        <div class="actions">
          <button class="primary-btn" data-action="play-again">Jogar novamente</button>
          <button class="secondary-btn" data-action="to-menu">Menu principal</button>
        </div>
      </div>
    </section>
  `;

  document.querySelector('[data-action="play-again"]').addEventListener('click', () => startTimedChallenge(gameState.timeLimit));
  document.querySelector('[data-action="to-menu"]').addEventListener('click', renderMenu);
  renderBestScores();
}

function performanceMessage(accuracy) {
  if (accuracy >= 85) return 'Excelente! Você conseguiu identificar muito bem os padrões de estabilidade.';
  if (accuracy >= 65) return 'Muito bom! Sua velocidade está boa, mas ainda vale observar com cuidado as estruturas limítrofes.';
  return 'Continue treinando! No modo treinamento, observe novamente as diferenças entre estável, limítrofe e instável.';
}

function renderBestScores() {
  const best2 = getBestScore('bestScore2min');
  const best5 = getBestScore('bestScore5min');
  const bestCustom = getBestScore('bestScoreCustom');
  const customTime = Number(localStorage.getItem('bestScoreCustomTime') || 0) || 0;

  const panel = document.createElement('section');
  panel.className = 'card training-screen';
  panel.innerHTML = `
    <div class="result-card">
      <h2>SEU RECORDE</h2>
      <div class="result-grid">
        <div class="result-row"><strong>2 minutos</strong><span>${best2} acertos</span></div>
        <div class="result-row"><strong>5 minutos</strong><span>${best5} acertos</span></div>
        <div class="result-row"><strong>Personalizado</strong><span>${bestCustom} acertos</span></div>
        <div class="result-row"><strong>Tempo</strong><span>${customTime ? formatTime(customTime) : '—'}</span></div>
      </div>
    </div>
  `;
  app.appendChild(panel);
}

function initialize() {
  if (QUESTION_DATA && QUESTION_DATA.length) {
    renderMenu();
    return;
  }

  app.innerHTML = `
    <section class="training-screen card">
      <div class="result-card">
        <h2>Dataset indisponível</h2>
        <p>Execute o preparo do dataset com o comando <strong>uv run python tools/prepare_web_dataset.py</strong>.</p>
      </div>
    </section>
  `;
}

initialize();
