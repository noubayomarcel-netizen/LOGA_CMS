/*
LOGA CMS - Scoreboard Timer Script (static/js/scoreboard_timer.js)
Handles match clock start, stop, reset, and phase/round configuration with multi-phase progression,
CSS cues, a visual progress bar, and phase summary/control integration.
*/

let timerInterval = null;
let elapsedSeconds = 0;
let roundDuration = 0; // in seconds
let currentPhaseIndex = 0;

// Define phases (rounds + breaks)
const phases = [
  { label: "Round 1", minutes: 3, type: "round" },
  { label: "Break", minutes: 1, type: "break" },
  { label: "Round 2", minutes: 3, type: "round" },
  { label: "Break", minutes: 1, type: "break" },
  { label: "Round 3", minutes: 3, type: "round" },
];

// DOM elements
const clockDisplay = document.getElementById("clockDisplay");
const startBtn = document.getElementById("startBtn");
const stopBtn = document.getElementById("stopBtn");
const resetBtn = document.getElementById("resetBtn");
const roundInput = document.getElementById("roundInput");
const phaseIndicator = document.getElementById("phaseIndicator");
const progressBar = document.getElementById("phaseProgress");

// Phase summary badges (optional panel)
function updatePhaseSummary() {
  phases.forEach((phase, index) => {
    const badge = document.getElementById(`phaseStatus${index + 1}`);
    if (!badge) return;

    if (index < currentPhaseIndex) {
      badge.className = "badge bg-success";
      badge.innerText = "Completed";
    } else if (index === currentPhaseIndex) {
      badge.className = "badge bg-warning text-dark";
      badge.innerText = "Active";
    } else {
      badge.className = "badge bg-secondary";
      badge.innerText = "Pending";
    }
  });
}

// ============================
// Clock Helpers
// ============================
function formatTime(seconds) {
  const mins = Math.floor(seconds / 60).toString().padStart(2, "0");
  const secs = (seconds % 60).toString().padStart(2, "0");
  return `${mins}:${secs}`;
}

function updateClock() {
  if (clockDisplay) {
    const remaining = roundDuration > 0 ? Math.max(roundDuration - elapsedSeconds, 0) : elapsedSeconds;
    clockDisplay.innerText = formatTime(remaining);
  }
  updateProgressBar();
}

// ============================
// Progress Bar
// ============================
function updateProgressBar() {
  if (!progressBar || roundDuration <= 0) return;
  const percent = Math.min((elapsedSeconds / roundDuration) * 100, 100);
  progressBar.style.width = percent + "%";
}

// ============================
// Phase Management
// ============================
function applyPhaseStyle(type) {
  if (!phaseIndicator) return;
  phaseIndicator.className = "mb-2"; // reset classes but keep spacing
  if (type === "round") {
    phaseIndicator.classList.add("phase-round");
  } else if (type === "break") {
    phaseIndicator.classList.add("phase-break");
  } else if (type === "complete") {
    phaseIndicator.classList.add("phase-complete");
  }
}

function loadPhase(index) {
  if (index < phases.length) {
    currentPhaseIndex = index;
    const phase = phases[index];
    roundDuration = phase.minutes * 60;
    elapsedSeconds = 0;
    if (phaseIndicator) {
      phaseIndicator.innerText = phase.label;
      applyPhaseStyle(phase.type);
    }
    updateClock();
    updatePhaseSummary();
  } else {
    // All phases complete
    stopClock();
    if (phaseIndicator) {
      phaseIndicator.innerText = "Match Complete";
      applyPhaseStyle("complete");
    }
    if (progressBar) progressBar.style.width = "100%";
    alert("✅ All phases finished!");
    updatePhaseSummary();
  }
}

function nextPhase() {
  loadPhase(currentPhaseIndex + 1);
}

// ============================
// Timer Controls
// ============================
function startClock() {
  if (timerInterval) return; // already running
  timerInterval = setInterval(() => {
    elapsedSeconds++;
    updateClock();

    // ✅ Auto-stop when round duration expires
    if (roundDuration > 0 && elapsedSeconds >= roundDuration) {
      stopClock();
      alert(`⏱️ ${phases[currentPhaseIndex].label} finished!`);
      nextPhase();
    }
  }, 1000);
}

function stopClock() {
  if (timerInterval) {
    clearInterval(timerInterval);
    timerInterval = null;
  }
}

function resetClock() {
  stopClock();
  elapsedSeconds = 0;
  loadPhase(0); // reset to first phase
}

// ============================
// Manual Round Configuration
// ============================
function setRoundDuration() {
  const minutes = parseInt(roundInput.value, 10);
  if (!isNaN(minutes) && minutes > 0) {
    roundDuration = minutes * 60;
    elapsedSeconds = 0;
    updateClock();
    if (phaseIndicator) {
      phaseIndicator.innerText = `Custom Round (${minutes} min)`;
      applyPhaseStyle("round");
    }
  } else {
    alert("Please enter a valid round length in minutes.");
  }
}

// ============================
// Match Control Toolbar
// ============================
const pauseBtn = document.getElementById("pauseBtn");
const skipBtn = document.getElementById("skipBtn");
const restartBtn = document.getElementById("restartBtn");

function pauseMatch() {
  stopClock();
  alert("⏸ Match paused. Press Start to resume.");
}

function skipPhase() {
  stopClock();
  alert(`⏭ Skipping ${phases[currentPhaseIndex].label}`);
  nextPhase();
}

function restartMatch() {
  stopClock();
  elapsedSeconds = 0;
  alert("🔄 Match restarted from Round 1.");
  loadPhase(0);
}

if (pauseBtn) pauseBtn.addEventListener("click", pauseMatch);
if (skipBtn) skip