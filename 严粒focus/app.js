const STORAGE_KEY = "focusData_v1";

const TIMER_CONFIG = {
  focus: 25 * 60,
  shortBreak: 5 * 60,
  longBreak: 15 * 60,
};

const ACHIEVEMENTS = [
  {
    id: "first_pomodoro",
    title: "First Step",
    description: "Complete your first Pomodoro session",
    condition: "Complete 1 Pomodoro",
    check: (state) => state.stats.pomodorosCompleted >= 1,
  },
  {
    id: "pomodoro_streak_10",
    title: "Focus Pro",
    description: "Complete 10 Pomodoros in a row",
    condition: "10 Pomodoros in a row",
    check: (state) => state.pomodoro.streak >= 10,
  },
  {
    id: "tasks_50",
    title: "Task Master",
    description: "Complete 50 tasks",
    condition: "Complete 50 tasks",
    check: (state) => state.stats.tasksCompleted >= 50,
  },
  {
    id: "streak_7_days",
    title: "Consistent Learner",
    description: "Use Focus for 7 consecutive days",
    condition: "7-day usage streak",
    check: (state) => state.usage.consecutiveDays >= 7,
  },
];

const DEFAULT_STATE = {
  tasks: [],
  stats: {
    pomodorosCompleted: 0,
    tasksCompleted: 0,
  },
  pomodoro: {
    phase: "focus",
    remaining: TIMER_CONFIG.focus,
    isRunning: false,
    sessionsCompleted: 0,
    streak: 0,
    lastTick: null,
  },
  audio: {
    mode: "rain",
    volume: 0.5,
    isPlaying: false,
  },
  achievements: {
    unlocked: {},
  },
  usage: {
    lastActiveDate: null,
    consecutiveDays: 0,
  },
};

const clone = (value) => {
  if (typeof structuredClone === "function") return structuredClone(value);
  return JSON.parse(JSON.stringify(value));
};

const dom = {
  timerDisplay: document.getElementById("timerDisplay"),
  timerStatus: document.getElementById("timerStatus"),
  sessionBadge: document.getElementById("sessionBadge"),
  startBtn: document.getElementById("startBtn"),
  pauseBtn: document.getElementById("pauseBtn"),
  resetBtn: document.getElementById("resetBtn"),
  timerProgress: document.getElementById("timerProgress"),
  currentPhase: document.getElementById("currentPhase"),
  completedPomodoros: document.getElementById("completedPomodoros"),
  pomodoroStreak: document.getElementById("pomodoroStreak"),
  taskForm: document.getElementById("taskForm"),
  taskInput: document.getElementById("taskInput"),
  taskList: document.getElementById("taskList"),
  completedList: document.getElementById("completedList"),
  achievementGrid: document.getElementById("achievementGrid"),
  celebration: document.getElementById("celebration"),
  celebrationTitle: document.getElementById("celebrationTitle"),
  celebrationDesc: document.getElementById("celebrationDesc"),
  celebrationClose: document.getElementById("celebrationClose"),
  statPomodoros: document.getElementById("statPomodoros"),
  statTasks: document.getElementById("statTasks"),
  statStreak: document.getElementById("statStreak"),
  audioToggle: document.getElementById("audioToggle"),
  volumeSlider: document.getElementById("volumeSlider"),
  audioHint: document.getElementById("audioHint"),
  modeButtons: Array.from(document.querySelectorAll(".mode")),
};

let state = loadState();
let timerInterval = null;

let audioContext = null;
let audioNodes = null;
let masterGain = null;

function loadState() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return clone(DEFAULT_STATE);
    const parsed = JSON.parse(raw);
    return mergeState(parsed, DEFAULT_STATE);
  } catch (error) {
    console.warn("Failed to load state, resetting.", error);
    return clone(DEFAULT_STATE);
  }
}

function mergeState(source, fallback) {
  const merged = clone(fallback);
  if (source && typeof source === "object") {
    if (Array.isArray(source.tasks)) merged.tasks = source.tasks;
    if (source.stats) {
      merged.stats.pomodorosCompleted = Number(source.stats.pomodorosCompleted) || 0;
      merged.stats.tasksCompleted = Number(source.stats.tasksCompleted) || 0;
    }
    if (source.pomodoro) {
      merged.pomodoro.phase = source.pomodoro.phase || "focus";
      merged.pomodoro.remaining = Number(source.pomodoro.remaining) || TIMER_CONFIG.focus;
      merged.pomodoro.isRunning = Boolean(source.pomodoro.isRunning);
      merged.pomodoro.sessionsCompleted = Number(source.pomodoro.sessionsCompleted) || 0;
      merged.pomodoro.streak = Number(source.pomodoro.streak) || 0;
      merged.pomodoro.lastTick = source.pomodoro.lastTick || null;
    }
    if (source.audio) {
      merged.audio.mode = source.audio.mode || "rain";
      merged.audio.volume = clamp(Number(source.audio.volume) || 0.5, 0, 1);
      merged.audio.isPlaying = Boolean(source.audio.isPlaying);
    }
    if (source.achievements && source.achievements.unlocked) {
      merged.achievements.unlocked = source.achievements.unlocked;
    }
    if (source.usage) {
      merged.usage.lastActiveDate = source.usage.lastActiveDate || null;
      merged.usage.consecutiveDays = Number(source.usage.consecutiveDays) || 0;
    }
  }
  return merged;
}

function saveState() {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
}

function clamp(value, min, max) {
  return Math.max(min, Math.min(max, value));
}

function formatTime(seconds) {
  const mins = Math.floor(seconds / 60);
  const secs = seconds % 60;
  return `${String(mins).padStart(2, "0")}:${String(secs).padStart(2, "0")}`;
}

function todayString() {
  const now = new Date();
  return now.toISOString().slice(0, 10);
}

function updateUsageStreak() {
  const today = todayString();
  const last = state.usage.lastActiveDate;
  if (!last) {
    state.usage.consecutiveDays = 1;
  } else if (last !== today) {
    const lastDate = new Date(last);
    const diffDays = Math.floor((new Date(today) - lastDate) / 86400000);
    if (diffDays === 1) {
      state.usage.consecutiveDays += 1;
    } else if (diffDays > 1) {
      state.usage.consecutiveDays = 1;
    }
  }
  state.usage.lastActiveDate = today;
  saveState();
}

function getPhaseLabel(phase) {
  if (phase === "shortBreak") return "Short Break";
  if (phase === "longBreak") return "Long Break";
  return "Focus";
}

function getPhaseDuration(phase) {
  return TIMER_CONFIG[phase] || TIMER_CONFIG.focus;
}

function updateTimerUI() {
  dom.timerDisplay.textContent = formatTime(state.pomodoro.remaining);
  dom.currentPhase.textContent = getPhaseLabel(state.pomodoro.phase);
  dom.completedPomodoros.textContent = state.stats.pomodorosCompleted;
  dom.pomodoroStreak.textContent = state.pomodoro.streak;
  dom.sessionBadge.textContent = `Round ${state.pomodoro.sessionsCompleted}`;

  const duration = getPhaseDuration(state.pomodoro.phase);
  const progress = 1 - state.pomodoro.remaining / duration;
  dom.timerProgress.style.width = `${clamp(progress, 0, 1) * 100}%`;

  dom.timerStatus.textContent = state.pomodoro.isRunning
    ? `${getPhaseLabel(state.pomodoro.phase)} in progress`
    : "Ready";

  dom.pauseBtn.disabled = !state.pomodoro.isRunning;
  dom.startBtn.disabled = state.pomodoro.isRunning;
}

function updateStatsUI() {
  dom.statPomodoros.textContent = state.stats.pomodorosCompleted;
  dom.statTasks.textContent = state.stats.tasksCompleted;
  dom.statStreak.textContent = state.usage.consecutiveDays;
}

function renderTasks() {
  dom.taskList.innerHTML = "";
  dom.completedList.innerHTML = "";

  state.tasks.forEach((task) => {
    const li = document.createElement("li");
    li.className = "task-item";

    const text = document.createElement("span");
    text.className = "task-text";
    text.textContent = task.text;

    const actions = document.createElement("div");
    actions.className = "task-actions";

    if (!task.completed) {
      const doneBtn = document.createElement("button");
      doneBtn.textContent = "Done";
      doneBtn.className = "ghost";
      doneBtn.addEventListener("click", () => completeTask(task.id));
      actions.appendChild(doneBtn);
    }

    const editBtn = document.createElement("button");
    editBtn.textContent = "Edit";
    editBtn.className = "ghost";
    editBtn.addEventListener("click", () => editTask(task.id));

    const delBtn = document.createElement("button");
    delBtn.textContent = "Delete";
    delBtn.className = "ghost";
    delBtn.addEventListener("click", () => deleteTask(task.id));

    actions.appendChild(editBtn);
    actions.appendChild(delBtn);

    li.appendChild(text);
    li.appendChild(actions);

    if (task.completed) {
      dom.completedList.appendChild(li);
    } else {
      dom.taskList.appendChild(li);
    }
  });
}

function addTask(text) {
  const trimmed = text.trim();
  if (!trimmed) {
    dom.taskInput.classList.add("error");
    setTimeout(() => dom.taskInput.classList.remove("error"), 600);
    return;
  }
  state.tasks.push({
    id: crypto.randomUUID(),
    text: trimmed,
    completed: false,
    createdAt: new Date().toISOString(),
    updatedAt: new Date().toISOString(),
  });
  dom.taskInput.value = "";
  saveState();
  renderTasks();
}

function completeTask(id) {
  const task = state.tasks.find((item) => item.id === id);
  if (!task || task.completed) return;
  task.completed = true;
  task.updatedAt = new Date().toISOString();
  state.stats.tasksCompleted += 1;
  saveState();
  renderTasks();
  updateStatsUI();
  checkAchievements();
}

function editTask(id) {
  const task = state.tasks.find((item) => item.id === id);
  if (!task) return;
  const updated = prompt("Edit task", task.text);
  if (updated === null) return;
  const trimmed = updated.trim();
  if (!trimmed) return;
  task.text = trimmed;
  task.updatedAt = new Date().toISOString();
  saveState();
  renderTasks();
}

function deleteTask(id) {
  state.tasks = state.tasks.filter((item) => item.id !== id);
  saveState();
  renderTasks();
}

function renderAchievements() {
  dom.achievementGrid.innerHTML = "";
  ACHIEVEMENTS.forEach((badge) => {
    const card = document.createElement("div");
    card.className = "achievement";
    const unlocked = state.achievements.unlocked[badge.id];
    if (!unlocked) card.classList.add("locked");

    const title = document.createElement("h4");
    title.textContent = badge.title;
    const desc = document.createElement("p");
    desc.textContent = badge.description;
    desc.className = "muted";
    const condition = document.createElement("span");
    condition.textContent = badge.condition;

    const time = document.createElement("span");
    time.textContent = unlocked
      ? `Unlocked at: ${new Date(unlocked).toLocaleString()}`
      : "Locked";

    card.appendChild(title);
    card.appendChild(desc);
    card.appendChild(condition);
    card.appendChild(time);

    dom.achievementGrid.appendChild(card);
  });
}

function unlockAchievement(badge) {
  if (state.achievements.unlocked[badge.id]) return;
  state.achievements.unlocked[badge.id] = new Date().toISOString();
  saveState();
  renderAchievements();
  showCelebration(badge);
}

function checkAchievements() {
  ACHIEVEMENTS.forEach((badge) => {
    if (badge.check(state)) unlockAchievement(badge);
  });
}

function showCelebration(badge) {
  dom.celebrationTitle.textContent = badge.title;
  dom.celebrationDesc.textContent = badge.description;
  dom.celebration.classList.add("show");
  dom.celebration.setAttribute("aria-hidden", "false");
}

function hideCelebration() {
  dom.celebration.classList.remove("show");
  dom.celebration.setAttribute("aria-hidden", "true");
}

function ensureAudioContext() {
  if (!audioContext) {
    audioContext = new (window.AudioContext || window.webkitAudioContext)();
    masterGain = audioContext.createGain();
    masterGain.connect(audioContext.destination);
  }
}

function createNoiseBuffer(type) {
  const sampleRate = audioContext.sampleRate;
  const length = sampleRate * 2;
  const buffer = audioContext.createBuffer(1, length, sampleRate);
  const data = buffer.getChannelData(0);

  if (type === "brown") {
    let lastOut = 0;
    for (let i = 0; i < length; i += 1) {
      const white = Math.random() * 2 - 1;
      lastOut = (lastOut + 0.02 * white) / 1.02;
      data[i] = lastOut * 3.5;
    }
  } else {
    for (let i = 0; i < length; i += 1) {
      data[i] = Math.random() * 2 - 1;
    }
  }

  return buffer;
}

function buildAudioGraph(mode) {
  const source = audioContext.createBufferSource();
  const useBrown = mode === "cafe";
  source.buffer = createNoiseBuffer(useBrown ? "brown" : "white");
  source.loop = true;

  let output = source;

  if (mode === "rain") {
    const highpass = audioContext.createBiquadFilter();
    highpass.type = "highpass";
    highpass.frequency.value = 500;
    const lowpass = audioContext.createBiquadFilter();
    lowpass.type = "lowpass";
    lowpass.frequency.value = 4000;
    source.connect(highpass);
    highpass.connect(lowpass);
    output = lowpass;
  }

  if (mode === "cafe") {
    const lowpass = audioContext.createBiquadFilter();
    lowpass.type = "lowpass";
    lowpass.frequency.value = 1200;
    source.connect(lowpass);
    output = lowpass;
  }

  const modeGain = audioContext.createGain();
  output.connect(modeGain);
  modeGain.connect(masterGain);

  return { source, modeGain };
}

function startAudio() {
  if (state.audio.mode === "none") {
    state.audio.isPlaying = false;
    updateAudioUI();
    saveState();
    return;
  }
  ensureAudioContext();
  audioContext.resume();
  if (audioNodes) stopAudio();
  audioNodes = buildAudioGraph(state.audio.mode);
  audioNodes.source.start();
  state.audio.isPlaying = true;
  applyAudioVolume();
  updateAudioUI();
  saveState();
}

function stopAudio() {
  if (audioNodes && audioNodes.source) {
    try {
      audioNodes.source.stop();
    } catch (error) {
      // 忽略
    }
  }
  audioNodes = null;
  state.audio.isPlaying = false;
  updateAudioUI();
  saveState();
}

function applyAudioVolume() {
  if (!masterGain) return;
  const base = state.audio.volume;
  const duck = state.pomodoro.phase === "focus" ? 1 : 0.4;
  masterGain.gain.value = clamp(base * duck, 0, 1);
}

function updateAudioUI() {
  dom.volumeSlider.value = Math.round(state.audio.volume * 100);
  dom.modeButtons.forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.sound === state.audio.mode);
  });
  dom.audioToggle.textContent = state.audio.isPlaying ? "Pause" : "Play";
  dom.audioHint.textContent = state.audio.isPlaying
    ? `${getAudioLabel(state.audio.mode)} playing`
    : "Press play and pick the ambience you like.";
}

function getAudioLabel(mode) {
  if (mode === "rain") return "Rain";
  if (mode === "cafe") return "Cafe";
  if (mode === "white") return "White Noise";
  return "Mute";
}

function playBeep() {
  ensureAudioContext();
  const oscillator = audioContext.createOscillator();
  const gain = audioContext.createGain();
  oscillator.type = "triangle";
  oscillator.frequency.value = 880;
  gain.gain.value = 0.12;
  oscillator.connect(gain);
  gain.connect(audioContext.destination);
  oscillator.start();
  oscillator.stop(audioContext.currentTime + 0.2);
}

function updateTimerBy(seconds) {
  let remaining = seconds;
  while (remaining > 0) {
    if (remaining >= state.pomodoro.remaining) {
      remaining -= state.pomodoro.remaining;
      handlePhaseComplete(true);
    } else {
      state.pomodoro.remaining -= remaining;
      remaining = 0;
    }
  }
}

function handlePhaseComplete(silent) {
  if (state.pomodoro.phase === "focus") {
    state.stats.pomodorosCompleted += 1;
    state.pomodoro.sessionsCompleted += 1;
    state.pomodoro.streak += 1;
    checkAchievements();
    updateStatsUI();
  }

  if (!silent) playBeep();

  if (state.pomodoro.phase === "focus") {
    const useLongBreak = state.pomodoro.sessionsCompleted % 4 === 0;
    state.pomodoro.phase = useLongBreak ? "longBreak" : "shortBreak";
    state.pomodoro.remaining = getPhaseDuration(state.pomodoro.phase);
  } else {
    state.pomodoro.phase = "focus";
    state.pomodoro.remaining = getPhaseDuration("focus");
  }

  applyAudioVolume();
  saveState();
}

function startTimer() {
  if (state.pomodoro.isRunning) return;
  ensureAudioContext();
  audioContext.resume();
  state.pomodoro.isRunning = true;
  state.pomodoro.lastTick = Date.now();
  saveState();
  updateTimerUI();
  timerInterval = setInterval(tickTimer, 500);
}

function pauseTimer() {
  state.pomodoro.isRunning = false;
  state.pomodoro.lastTick = null;
  saveState();
  updateTimerUI();
  if (timerInterval) clearInterval(timerInterval);
  timerInterval = null;
}

function resetTimer() {
  state.pomodoro.phase = "focus";
  state.pomodoro.remaining = TIMER_CONFIG.focus;
  state.pomodoro.isRunning = false;
  state.pomodoro.lastTick = null;
  state.pomodoro.streak = 0;
  saveState();
  updateTimerUI();
  if (timerInterval) clearInterval(timerInterval);
  timerInterval = null;
  applyAudioVolume();
}

function tickTimer() {
  if (!state.pomodoro.isRunning || !state.pomodoro.lastTick) return;
  const now = Date.now();
  const delta = Math.floor((now - state.pomodoro.lastTick) / 1000);
  if (delta <= 0) return;
  state.pomodoro.lastTick = now;
  updateTimerBy(delta);
  saveState();
  updateTimerUI();
}

function restoreTimer() {
  if (!state.pomodoro.isRunning || !state.pomodoro.lastTick) {
    updateTimerUI();
    return;
  }
  const elapsed = Math.floor((Date.now() - state.pomodoro.lastTick) / 1000);
  if (elapsed > 0) {
    updateTimerBy(elapsed);
    state.pomodoro.lastTick = Date.now();
  }
  timerInterval = setInterval(tickTimer, 500);
  updateTimerUI();
}

function init() {
  updateUsageStreak();
  updateStatsUI();
  renderTasks();
  renderAchievements();
  updateTimerUI();
  updateAudioUI();
  restoreTimer();
  checkAchievements();

  dom.taskForm.addEventListener("submit", (event) => {
    event.preventDefault();
    addTask(dom.taskInput.value);
  });

  dom.startBtn.addEventListener("click", startTimer);
  dom.pauseBtn.addEventListener("click", pauseTimer);
  dom.resetBtn.addEventListener("click", resetTimer);

  dom.celebrationClose.addEventListener("click", hideCelebration);

  dom.audioToggle.addEventListener("click", () => {
    if (state.audio.isPlaying) {
      stopAudio();
    } else {
      startAudio();
    }
  });

  dom.modeButtons.forEach((btn) => {
    btn.addEventListener("click", () => {
      state.audio.mode = btn.dataset.sound;
      saveState();
      if (state.audio.isPlaying) {
        startAudio();
      } else {
        updateAudioUI();
      }
    });
  });

  dom.volumeSlider.addEventListener("input", (event) => {
    state.audio.volume = clamp(event.target.value / 100, 0, 1);
    applyAudioVolume();
    saveState();
    updateAudioUI();
  });

  window.addEventListener("beforeunload", () => {
    saveState();
  });
}

init();
