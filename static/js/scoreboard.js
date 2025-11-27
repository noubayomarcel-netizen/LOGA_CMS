/*
LOGA CMS - Scoreboard Script (static/js/scoreboard.js)
Handles clock, scoring, phases, sounds, match controls, phase cues, and a visual progress bar.
*/

let clockInterval = null;
let totalSeconds = 0;
let phaseIndex = 0;
let phases = [];
let phaseLabels = [];

function el(id) { return document.getElementById(id); }

// Audio elements
let sndEndPeriod, sndEndMatch, sndCountdown;

// ============================
// Clock Controls
// ============================
function startClock() {
  if (!clockInterval && totalSeconds > 0) {
    clockInterval = setInterval(() => {
      if (totalSeconds > 0) {
        totalSeconds--;
        updateClockDisplay();
        updateProgressBar();

        // Countdown beep in last 10 seconds
        if (totalSeconds <= 10 && el("soundCountdown")?.checked && sndCountdown) {
          try { sndCountdown.currentTime = 0; sndCountdown.play(); } catch (_) {}
        }
      } else {
        pauseClock();

        // End-of-period sound
        if (el("soundEndPeriod")?.checked && sndEndPeriod) {
          try { sndEndPeriod.currentTime = 0; sndEndPeriod.play(); } catch (_) {}
        }

        // Advance to next phase or end match
        if (phaseIndex < phases.length - 1) {
          phaseIndex++;
          totalSeconds = phases[phaseIndex];
          updateClockDisplay();
          updatePhaseIndicator();
          resetProgressBarForPhase();
          if (el("autoContinue")?.checked) startClock();
        } else {
          // End-of-match sound
          if (el("soundEndMatch")?.checked && sndEndMatch) {
            try { sndEndMatch.currentTime = 0; sndEndMatch.play(); } catch (_) {}
          }
          setPhaseCompleteStyle();
        }
      }
    }, 1000);
  }
}

function pauseClock() {
  if (clockInterval) {
    clearInterval(clockInterval);
    clockInterval = null;
  }
}

function resetClock() {
  pauseClock();
  phaseIndex = 0;
  totalSeconds = phases.length ? phases[0] : 0;
  updateClockDisplay();
  updatePhaseIndicator();
  resetProgressBarForPhase();
}

function updateClockDisplay() {
  const minutes = String(Math.floor(totalSeconds / 60)).padStart(2, "0");
  const seconds = String(totalSeconds % 60).padStart(2, "0");
  const display = el("clockDisplay");
  if (display) display.textContent = `${minutes}:${seconds}`;
}

// ============================
// Progress Bar
// ============================
function updateProgressBar(forcePercent) {
  const bar = el("phaseProgress");
  if (!bar) return;
  const currentPhaseSeconds = phases[phaseIndex] || 0;
  const used = currentPhaseSeconds - totalSeconds;
  const percent = typeof forcePercent === "number"
    ? forcePercent
    : currentPhaseSeconds > 0 ? Math.min((used / currentPhaseSeconds) * 100, 100) : 0;
  bar.style.width = `${percent}%`;
}

function resetProgressBarForPhase() {
  updateProgressBar(0);
}

// ============================
// Phase Indicator + Cues
// ============================
function updatePhaseIndicator() {
  const indicator = el("phaseIndicator");
  if (!indicator) return;

  if (!phases.length) {
    indicator.textContent = "Phase: —";
    indicator.className = "mb-2 phase-complete";
    return;
  }

  const label = phaseLabels[phaseIndex] || "Phase";
  indicator.textContent = `Phase: ${label}`;

  indicator.className = ""; // reset
  indicator.classList.add("mb-2");
  if (label.toLowerCase().includes("break")) {
    indicator.classList.add("phase-break");
  } else if (label.toLowerCase().includes("round")) {
    indicator.classList.add("phase-round");
  } else {
    indicator.classList.add("phase-complete");
  }

  updatePhaseSummary();
}

function setPhaseCompleteStyle() {
  const indicator = el("phaseIndicator");
  if (!indicator) return;
  indicator.textContent = "Phase: Match Complete";
  indicator.className = "mb-2 phase-complete";
  updateProgressBar(100);
  updatePhaseSummary(true);
}

// ============================
// Reset Match (scores + phases)
// ============================
function resetMatch() {
  resetClock();
  const redScoreEl = el("redScore");
  const blueScoreEl = el("blueScore");
  if (redScoreEl) redScoreEl.textContent = "0";
  if (blueScoreEl) blueScoreEl.textContent = "0";
  scoreHistory.red = [];
  scoreHistory.blue = [];
}

// ============================
// Scoring + Undo
// ============================
let scoreHistory = { red: [], blue: [] };

function addScore(side, points) {
  const scoreElement = el(`${side}Score`);
  if (!scoreElement) return;
  let currentScore = parseInt(scoreElement.textContent, 10);
  if (isNaN(currentScore)) currentScore = 0;
  scoreHistory[side].push(currentScore);
  scoreElement.textContent = currentScore + points;
}

function undoScore(side) {
  const scoreElement = el(`${side}Score`);
  if (!scoreElement || !scoreHistory[side].length) return;
  scoreElement.textContent = scoreHistory[side].pop();
}

// ============================
// Style/Time Options
// ============================
function loadTimeOptions() {
  const styleSelect = el("styleSelect");
  const timeSelect = el("timeSelect");
  if (!styleSelect || !timeSelect) return;

  const style = styleSelect.value;
  timeSelect.innerHTML = "";

  if (style === "bjj") {
    [6, 5, 4, 3, 2].forEach(min => {
      timeSelect.innerHTML += `<option value="${min * 60}">${min} minutes</option>`;
    });
  } else if (style === "wrestling") {
    timeSelect.innerHTML += `<option value="180-30-180">3:00 + 0:30 break + 3:00</option>`;
    timeSelect.innerHTML += `<option value="120-30-120">2:00 + 0:30 break + 2:00</option>`;
  }
  if (timeSelect.options.length) timeSelect.selectedIndex = 0;
}

function setPhases() {
  const styleSelect = el("styleSelect");
  const timeSelect = el("timeSelect");
  if (!styleSelect || !timeSelect) return;

  const style = styleSelect.value;
  const val = timeSelect.value;

  if (style === "bjj") {
    const seconds = parseInt(val, 10);
    phases = [seconds];
    phaseLabels = [`${Math.floor(seconds / 60)} min round`;
    ];
  } else if (style === "wrestling") {
    const parts = val.split("-").map(v => parseInt(v, 10));
    phases = parts;
    phaseLabels = ["Round 1", "Break", "Round 2"];
  } else {
    phases = [];
    phaseLabels = [];
  }

  phaseIndex = 0;
  totalSeconds = phases.length ? phases[0] : 0;
  updateClockDisplay();
  updatePhaseIndicator();
  resetProgressBarForPhase();
}

// ============================
// Action Buttons
// ============================
function loadActionButtons(style) {
  const redButtons = el("redButtons");
  const blueButtons = el("blueButtons");
  if (!redButtons || !blueButtons) return;

  redButtons.innerHTML = "";
  blueButtons.innerHTML = "";

  const actions = style === "wrestling"
    ? [
        { label: "Reverse", points: 1 },
        { label: "Stepping Out", points: 1 },
        { label: "Takedown", points: 2 },
        { label: "Takedown Exposure", points: 4 },
        { label: "Exposure", points: 2 },
        { label: "Foul", points: 0 },
      ]
    : [
        { label: "Sweep", points: 2 },
        { label: "Knee on Belly", points: 2 },
        { label: "Guard Pass", points: 3 },
        { label: "Mount", points: 4 },
        { label: "Back Control", points: 4 },
        { label: "Advantage", points: 0 },
        { label: "Penalty", points: 0 },
      ];

  actions.forEach(a => {
    redButtons.innerHTML += `<button class="btn btn-light btn-sm" onclick="addScore('red', ${a.points})">${a.label}</button> `;
    blueButtons.innerHTML += `<button class="btn btn-light btn-sm" onclick="addScore('blue', ${a.points})">${a.label}</button> `;
  });
}

// ============================
// Phase Summary Panel
// ============================
function updatePhaseSummary(matchComplete = false) {
  const count = phaseLabels.length;
  for (let i = 0; i < count; i++) {
    const badge = el(`phaseStatus${i + 1}`);
    if (!badge) continue;

    if (matchComplete || i < phaseIndex) {
      badge.className = "badge bg-success";
      badge.innerText = "Completed";
    } else if (i === phaseIndex) {
      badge.className = "badge bg-warning text-dark";
      badge.innerText = "Active";
    } else {
      badge.className = "badge bg-secondary";
      badge.innerText = "Pending";
    }
  }
}

// ============================
// Next Match
// ============================
function wireNextMatchButton() {
  const btn = el("nextMatchBtn");
  if (!btn) return;
  btn.addEventListener("click", () => {
    const h4 = el("matchInfo")?.querySelector("h4");
    if (!h4) return;
    const m = h4.textContent.match(/Match #(\d+)/);
    const currentMatch = m ? parseInt(m[1], 10) : 0;
    h4.textContent = `Match #${currentMatch + 1} — Quarter Final`;
    resetMatch();
  });
}

// ============================
// End Match (form submit with current scores)
// ============================
function wireEndMatchForm() {
  const form = el("endMatchForm");
  if (!form) return;
  form.addEventListener("submit", (e) => {
    e.preventDefault();

    const redScoreEl = el("redScore");
    const blueScoreEl = el("blueScore");
    if (redScoreEl) el("endFightRedScore").value = redScoreEl.textContent;
    if (blueScoreEl) el("endFightBlueScore").value = blueScoreEl.textContent;

    if (el("soundEndMatch")?.checked && sndEndMatch) {
      try { sndEndMatch.currentTime = 0; sndEndMatch.play(); } catch (_) {}
    }

    // slight delay for UX (play sound, show final)
    setTimeout(() => form.submit(), 500);
  });
}

// ============================
// Match Control Toolbar
// ============================
function wireMatchControls() {
  const pauseBtn = el("pauseBtn");
  const skipBtn = el("skipBtn");
  const restartBtn = el("restartBtn");
  const startBtn = el("startBtn");
  const stopBtn = el("stopBtn");
  const resetBtn = el("resetBtn");

  if (pauseBtn) pauseBtn.addEventListener("click", pauseClock);

  if (skipBtn) {
    skipBtn.addEventListener("click", () => {
      pauseClock();
      if (phaseIndex < phases.length - 1) {
        phaseIndex++;
        totalSeconds = phases[phaseIndex];
        updateClockDisplay();
        updatePhaseIndicator();
        resetProgressBarForPhase();
      } else {
        setPhaseCompleteStyle();
      }
    });
  }

  if (restartBtn) restartBtn.addEventListener("click", resetMatch);

  if (startBtn) startBtn.addEventListener("click", startClock);
  if (stopBtn) stopBtn.addEventListener("click", pauseClock);
  if (resetBtn) resetBtn.addEventListener("click", resetClock);
}

// ============================
// Audio Setup
// ============================
function initAudio() {
  sndEndPeriod = el("sndEndPeriod");
  sndEndMatch = el("sndEndMatch");
  sndCountdown = el("sndCountdown");
}

// ============================
// Init
// ============================
function initScoreboard() {
  initAudio();

  const styleSelect = el("styleSelect");
  const timeSelect = el("timeSelect");

  if (styleSelect) {
    styleSelect.addEventListener("change", () => {
      loadTimeOptions();
      setPhases();
      loadActionButtons(styleSelect.value);
    });
  }
  if (timeSelect) {
    timeSelect.addEventListener("change", setPhases);
  }

  // Initial load
  const initialStyle = styleSelect?.value || "bjj";
  loadTimeOptions();
  setPhases();
  loadActionButtons(initialStyle);

  wireNextMatchButton();
  wireEndMatchForm();
  wireMatchControls();

  updateClockDisplay();
  updatePhaseIndicator();
  resetProgressBarForPhase();
}

document.addEventListener("DOMContentLoaded", initScoreboard);
