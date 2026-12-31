import {
  PROGRAM_META,
  GOLDEN_RULES,
  CONTRAINDICATIONS,
  RED_FLAGS,
  WHEN_TO_SEE_DOCTOR,
  PROGRESSION_PROTOCOL,
  BASELINE_METRICS,
  STRENGTH_LOG_EXERCISES,
  DAILY_LOG_EXERCISES,
  DAY_KEYS,
  WEEKLY_SCHEDULE,
  TRAINING_GROUPS,
  EXERCISES,
  EXERCISE_MAP,
} from "./data/program-data.js";
import { ILLUSTRATIONS } from "./data/illustrations.js";

const plateSrc = (id) => `./data/plates/ex${String(id).padStart(2, "0")}.webp`;

const STORAGE_KEY = "pelvic_neck_program_state_v1";
const AR_DIGITS = ["٠", "١", "٢", "٣", "٤", "٥", "٦", "٧", "٨", "٩"];

const toAr = (val) => String(val).replace(/\d/g, (d) => AR_DIGITS[Number(d)]);
const esc = (str) =>
  String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");

function getDefaultDayKey() {
  // JS getDay(): 0=Sun..6=Sat -> map to PDF week (Sat..Fri)
  const map = ["sun", "mon", "tue", "wed", "thu", "fri", "sat"];
  return map[new Date().getDay()] || "sat";
}

function defaultState() {
  return {
    activeWeek: 1,
    activeDay: getDefaultDayKey(),
    activeView: "today",
    exerciseFilter: "all",
    exerciseSearch: "",
    logTab: "schedule",
    todayFilter: "all", // all | daily
    // progress[week][day][exerciseId] = { sets: boolean[], reps: string, weight: string, done: boolean }
    progress: {},
    // strengthLog[exerciseId][week] = string (e.g. "20×10")
    strengthLog: {},
    // dailyGrid[week][exerciseId][dayKey] = boolean
    dailyGrid: {},
    // painLog[area][week] = number|""
    painLog: { si_left: {}, neck_left: {} },
    // baseline[metricId][col] = string (col: day1 | week4 | week8)
    baseline: {},
    // clinicianNotes = [{ id, date, examiner, assessment, changes }]
    clinicianNotes: [],
    timer: {
      mode: "hold", // hold | rest | breathing
      duration: 20,
      prepEnabled: true,
      soundEnabled: true,
    },
  };
}

function loadState() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return defaultState();
    const parsed = JSON.parse(raw);
    const base = defaultState();
    return {
      ...base,
      ...parsed,
      timer: { ...base.timer, ...(parsed.timer || {}) },
      painLog: {
        si_left: { ...(parsed.painLog?.si_left || {}) },
        neck_left: { ...(parsed.painLog?.neck_left || {}) },
      },
    };
  } catch {
    return defaultState();
  }
}

let state = loadState();
let deferredInstallPrompt = null;
let wakeLock = null;
let toastTimer = null;

function saveState() {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
  } catch {
    showToast("تعذّر حفظ البيانات على الجهاز");
  }
}

function showToast(msg) {
  const el = document.getElementById("toast");
  if (!el) return;
  el.textContent = msg;
  el.classList.remove("is-hidden");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.add("is-hidden"), 2400);
}

/* ---------- Progress Helpers ---------- */
function getEntry(week, day, exId) {
  const ex = EXERCISE_MAP[exId];
  const setsCount = ex ? ex.sets : 1;
  const raw = state.progress?.[week]?.[day]?.[exId];
  if (!raw) {
    return { sets: Array(setsCount).fill(false), reps: "", weight: "", done: false };
  }
  const sets = Array.isArray(raw.sets) ? raw.sets.slice(0, setsCount) : Array(setsCount).fill(false);
  while (sets.length < setsCount) sets.push(false);
  return { sets, reps: raw.reps || "", weight: raw.weight || "", done: Boolean(raw.done) };
}

function setEntry(week, day, exId, patch) {
  if (!state.progress[week]) state.progress[week] = {};
  if (!state.progress[week][day]) state.progress[week][day] = {};
  const prev = getEntry(week, day, exId);
  const next = { ...prev, ...patch };
  state.progress[week][day][exId] = next;

  // Keep daily block grid synced when completing daily exercises!
  if (DAILY_LOG_EXERCISES.includes(exId)) {
    if (!state.dailyGrid[week]) state.dailyGrid[week] = {};
    if (!state.dailyGrid[week][exId]) state.dailyGrid[week][exId] = {};
    state.dailyGrid[week][exId][day] = next.done;
  }
  saveState();
}

function getDayCompletion(week, dayKey) {
  const sch = WEEKLY_SCHEDULE.find((d) => d.key === dayKey);
  if (!sch) return { done: 0, total: 0, pct: 0 };
  const total = sch.exerciseIds.length;
  const done = sch.exerciseIds.filter((id) => getEntry(week, dayKey, id).done).length;
  return { done, total, pct: total ? Math.round((done / total) * 100) : 0 };
}

function weekHasProgress(week) {
  return DAY_KEYS.some(({ key }) => getDayCompletion(week, key).done > 0);
}

function getProgressionPhase(week) {
  return PROGRESSION_PROTOCOL.rows.find((r) => r.weeks.includes(Number(week))) || PROGRESSION_PROTOCOL.rows[0];
}

/* ---------- Icons Helper ---------- */
const ICONS = {
  alert: `<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10.29 3.86 1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0Z"/><path d="M12 9v4m0 4h.01"/></svg>`,
  clock: `<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>`,
  search: `<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>`,
  download: `<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v12m0 0-4-4m4 4 4-4"/><path d="M4 17v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2"/></svg>`,
  info: `<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 16v-4m0-4h.01"/></svg>`,
};

/* ---------- Shared Components ---------- */
function renderDisclaimerCard() {
  return `
    <aside class="disclaimer-card" role="note" aria-label="${esc(PROGRAM_META.disclaimerTitle)}">
      <div class="disclaimer-icon">${ICONS.alert}</div>
      <div class="disclaimer-body">
        <h2 class="disclaimer-title">${esc(PROGRAM_META.disclaimerTitle)}</h2>
        <p class="disclaimer-text">${esc(PROGRAM_META.disclaimerText)}</p>
      </div>
    </aside>`;
}

function renderExerciseCardHTML(ex, { inModal = false } = {}) {
  const week = state.activeWeek;
  const day = state.activeDay;
  const entry = getEntry(week, day, ex.id);
  const doneSetsCount = entry.sets.filter(Boolean).length;

  const setsButtons = entry.sets
    .map(
      (isDone, idx) => `
      <button type="button"
        class="set-btn ${isDone ? "is-done" : ""}"
        data-action="toggle-set"
        data-ex-id="${ex.id}"
        data-set-idx="${idx}"
        aria-pressed="${isDone}"
        aria-label="المجموعة ${toAr(idx + 1)}">
        ${isDone ? "✓ " : ""}م${toAr(idx + 1)}
      </button>`
    )
    .join("");

  const timerBtn = ex.timerPreset
    ? `<button type="button" class="btn btn-soft btn-sm"
         data-action="launch-timer"
         data-mode="${esc(ex.timerPreset.mode)}"
         data-seconds="${ex.timerPreset.seconds}"
         data-label="${esc(ex.timerPreset.label)}">
         ${ICONS.clock}
         <span>مؤقت ${esc(ex.timerPreset.mode === "breathing" ? "٢ د" : toAr(ex.timerPreset.seconds) + " ث")}</span>
       </button>`
    : `<button type="button" class="btn btn-soft btn-sm"
         data-action="launch-timer"
         data-mode="rest"
         data-seconds="${ex.restSeconds || 60}"
         data-label="راحة · ${esc(ex.nameAr)}">
         ${ICONS.clock}
         <span>راحة ${toAr(ex.restSeconds || 60)} ث</span>
       </button>`;

  const groupChips = ex.groups
    .map((g) => `<span class="pill pill-neutral">${esc(TRAINING_GROUPS[g]?.label || g)}</span>`)
    .join("");

  return `
    <article class="ex-card ${entry.done ? "is-complete" : ""}" id="${inModal ? "modal-" : ""}ex-card-${ex.id}">
      <div class="ex-media-wrap">
        <div class="ex-pair">
          <figure class="ex-panel">
            <button type="button" class="ex-media" data-action="zoom-image" data-anim="${prefersReducedMotion() ? "off" : "on"}" data-ex-id="${ex.id}" aria-label="تكبير حركة ${esc(ex.nameAr)}">
              <span class="ex-art" role="img" aria-label="${esc(ex.imageAlt)}">${ILLUSTRATIONS[ex.id] || ""}</span>
              <span class="ex-zoom-hint">تكبير</span>
            </button>
            <figcaption class="ex-cap">الحركة</figcaption>
          </figure>
          <figure class="ex-panel">
            <button type="button" class="ex-media ex-media-plate" data-action="zoom-image" data-ex-id="${ex.id}" aria-label="تكبير الرسم الأصلي لـ ${esc(ex.nameAr)}">
              <img class="ex-plate" src="${plateSrc(ex.id)}" alt="الرسم الأصلي: ${esc(ex.nameAr)}" loading="lazy" decoding="async">
              <span class="ex-zoom-hint">تكبير</span>
            </button>
            <figcaption class="ex-cap">الرسم الأصلي</figcaption>
          </figure>
        </div>
        <span class="ex-num-badge">تمرين ${toAr(ex.id)} من ١٩</span>
        <button type="button" class="ex-anim-toggle" data-action="toggle-anim" aria-pressed="false" aria-label="إيقاف حركة الرسم">${animToggleInner()}</button>
      </div>

      <div class="ex-body">
        <div class="ex-header-row">
          <div>
            <h3 class="ex-title">${esc(ex.nameAr)}</h3>
            <span class="ex-en">${esc(ex.nameEn)}</span>
          </div>
          <button type="button"
            class="check-circle ${entry.done ? "is-checked" : ""}"
            data-action="toggle-done"
            data-ex-id="${ex.id}"
            aria-pressed="${entry.done}"
            aria-label="تحديد تمرين ${esc(ex.nameAr)} كمكتمل">✓</button>
        </div>

        <div class="pills-row">
          <span class="pill tabular">${esc(ex.prescription)}</span>
          <span class="pill pill-neutral">التمبو: ${esc(ex.tempo)}</span>
          ${ex.sideCue ? `<span class="pill pill-side">${esc(ex.sideCue)}</span>` : ""}
        </div>

        <p class="ex-cue">${esc(ex.cue)}</p>

        <div class="ex-why">
          <span class="ex-why-label">ليه التمرين ده ليك</span>
          <p>${esc(ex.why)}</p>
        </div>

        <div class="detail-grid">
          <div class="detail-block">
            <h4>الأداء الصحيح</h4>
            <p>${esc(ex.how)} <span style="color:var(--ink-muted)">(${esc(ex.tempoDetail)})</span></p>
          </div>

          <div class="detail-block is-mistakes">
            <h4>الأخطاء الشائعة</h4>
            <ol>
              ${ex.mistakes.map((m) => `<li>${esc(m)}</li>`).join("")}
            </ol>
          </div>

          <div class="detail-block">
            <h4>هتحس فين</h4>
            <p>${esc(ex.feel)}</p>
          </div>

          <div class="detail-block">
            <h4>معيار التدرج</h4>
            <p>${esc(ex.progression)}</p>
          </div>
        </div>

        ${ex.note ? `<p class="ex-note">${esc(ex.note)}</p>` : ""}

        <div class="pills-row">${groupChips}</div>

        <!-- Per-exercise device-saved tracker -->
        <div class="ex-tracker">
          <div class="ex-tracker-head">
            <span class="ex-tracker-title">تسجيل اليوم · الأسبوع ${toAr(week)} (${esc(DAY_KEYS.find((d) => d.key === day)?.label || "")})</span>
            <span class="section-sub tabular">${toAr(doneSetsCount)} / ${toAr(ex.sets)} مجموعات</span>
          </div>

          <div class="sets-row">
            ${setsButtons}
          </div>

          <div class="tracker-inputs">
            <div class="field">
              <label for="${inModal ? "m-" : ""}reps-${ex.id}">التكرار / المدة المنفّذة</label>
              <input id="${inModal ? "m-" : ""}reps-${ex.id}"
                type="text"
                inputmode="text"
                placeholder="${esc(ex.repsTarget)}"
                value="${esc(entry.reps)}"
                data-action="input-entry"
                data-ex-id="${ex.id}"
                data-field="reps" />
            </div>
            <div class="field">
              <label for="${inModal ? "m-" : ""}weight-${ex.id}">الوزن / المقاومة (اختياري)</label>
              <input id="${inModal ? "m-" : ""}weight-${ex.id}"
                type="text"
                inputmode="decimal"
                placeholder="مثال: ١٠ كجم"
                value="${esc(entry.weight)}"
                data-action="input-entry"
                data-ex-id="${ex.id}"
                data-field="weight" />
            </div>
          </div>

          <div class="ex-actions">
            ${timerBtn}
            <button type="button"
              class="btn ${entry.done ? "btn-secondary" : "btn-primary"} btn-sm"
              style="flex:1"
              data-action="toggle-done"
              data-ex-id="${ex.id}">
              ${entry.done ? "✓ تم إنجاز التمرين" : "تحديد كمكتمل"}
            </button>
          </div>
        </div>
      </div>
    </article>`;
}

/* ---------- VIEW 1: Today & 8-Week Schedule ---------- */
function renderTodayView() {
  const el = document.getElementById("view-today");
  const week = state.activeWeek;
  const dayKey = state.activeDay;
  const dayObj = WEEKLY_SCHEDULE.find((d) => d.key === dayKey) || WEEKLY_SCHEDULE[0];
  const phase = getProgressionPhase(week);
  const comp = getDayCompletion(week, dayKey);

  const displayIds =
    state.todayFilter === "daily"
      ? dayObj.exerciseIds.filter((id) => EXERCISE_MAP[id].groups.includes("daily"))
      : dayObj.exerciseIds;

  const weekButtons = Array.from({ length: 8 }, (_, i) => {
    const w = i + 1;
    const isAct = w === week;
    const hasP = weekHasProgress(w);
    return `
      <button type="button"
        class="week-btn ${isAct ? "is-active" : ""} ${hasP ? "has-progress" : ""}"
        data-action="set-week"
        data-week="${w}"
        aria-pressed="${isAct}">
        <span style="font-size:0.68rem">أسبوع</span>
        <span class="wk-num tabular">${toAr(w)}</span>
      </button>`;
  }).join("");

  const dayChips = WEEKLY_SCHEDULE.map((d) => {
    const c = getDayCompletion(week, d.key);
    const isDone = c.total > 0 && c.done === c.total;
    return `
      <button type="button"
        class="day-chip ${d.type === "gym" ? "is-gym" : ""} ${d.key === dayKey ? "is-active" : ""} ${isDone ? "is-done" : ""}"
        data-action="set-day"
        data-day="${d.key}"
        aria-pressed="${d.key === dayKey}">
        <span class="day-chip-name">${esc(d.day)}</span>
        <span class="day-chip-kind">${esc(d.sessionLabel)}</span>
      </button>`;
  }).join("");

  const checklistHTML = displayIds
    .map((id) => {
      const ex = EXERCISE_MAP[id];
      const entry = getEntry(week, dayKey, id);
      const setBtns = entry.sets
        .map(
          (ok, idx) => `
          <button type="button"
            class="set-btn ${ok ? "is-done" : ""}"
            data-action="toggle-set"
            data-ex-id="${ex.id}"
            data-set-idx="${idx}"
            aria-label="المجموعة ${toAr(idx + 1)}">
            ${ok ? "✓" : "م" + toAr(idx + 1)}
          </button>`
        )
        .join("");

      return `
        <div class="session-item ${entry.done ? "is-complete" : ""}">
          <div class="session-item-main">
            <button type="button" class="session-thumb" data-action="open-exercise" data-ex-id="${ex.id}" aria-label="عرض تفاصيل ${esc(ex.nameAr)}">
              <span class="ex-art ex-art-thumb" aria-hidden="true">${ILLUSTRATIONS[ex.id] || ""}</span>
            </button>
            <div class="session-item-info" data-action="open-exercise" data-ex-id="${ex.id}" style="cursor:pointer">
              <h4 class="session-item-name">${esc(ex.nameAr)}</h4>
              <p class="session-item-meta">
                <span>${esc(ex.prescription)}</span>
                <span>·</span>
                <span>${esc(ex.tempo)}</span>
              </p>
            </div>
            <button type="button"
              class="check-circle ${entry.done ? "is-checked" : ""}"
              data-action="toggle-done"
              data-ex-id="${ex.id}"
              aria-pressed="${entry.done}"
              aria-label="إنجاز ${esc(ex.nameAr)}">✓</button>
          </div>
          <div class="session-item-controls">
            <div class="sets-row">
              <span class="sets-label">المجموعات:</span>
              ${setBtns}
            </div>
            <div class="mini-btn-row">
              ${
                ex.timerPreset
                  ? `<button type="button" class="btn-link-soft is-timer" data-action="launch-timer" data-mode="${esc(ex.timerPreset.mode)}" data-seconds="${ex.timerPreset.seconds}" data-label="${esc(ex.timerPreset.label)}">${ICONS.clock}<span>${ex.timerPreset.mode === "breathing" ? "٢ د" : toAr(ex.timerPreset.seconds) + " ث"}</span></button>`
                  : ""
              }
              <button type="button" class="btn-link-soft" data-action="open-exercise" data-ex-id="${ex.id}">التفاصيل</button>
            </div>
          </div>
        </div>`;
    })
    .join("");

  const painAlert = getRecentPainWarning();

  el.innerHTML = `
    <div class="page-head">
      <h1 class="page-title">${esc(PROGRAM_META.title)}</h1>
      <p class="page-lead">${esc(PROGRAM_META.subtitle)}</p>
    </div>

    ${renderDisclaimerCard()}

    ${painAlert ? `<div class="pain-alert" role="alert">${painAlert}</div>` : ""}

    <div class="stats-grid">
      ${PROGRAM_META.stats
        .map(
          (s) => `
          <div class="stat-tile">
            <span class="stat-val tabular">${esc(s.value)}</span>
            <span class="stat-lbl">${esc(s.label)}</span>
          </div>`
        )
        .join("")}
    </div>

    <div>
      <div class="section-heading">
        <span>اختر الأسبوع</span>
        <button type="button" class="btn-link-soft" data-action="goto-view" data-view="log">سجل التدرج</button>
      </div>
      <div class="week-strip" role="group" aria-label="الأسابيع من ١ إلى ٨">${weekButtons}</div>
      <div class="phase-banner">
        <div class="phase-head">
          <span class="phase-label">${esc(phase.label)}</span>
          <span class="phase-badge">الأسبوع ${toAr(week)} من ٨</span>
        </div>
        <p class="phase-load">${esc(phase.load)}</p>
        <p class="phase-watch">المؤشر: ${esc(phase.indicator)}</p>
      </div>
    </div>

    <div>
      <h2 class="section-heading">الجدول الأسبوعي</h2>
      <p class="section-sub" style="margin-bottom:6px">${esc(PROGRAM_META.scheduleNote)}</p>
      <div class="days-grid" role="group" aria-label="أيام الأسبوع">${dayChips}</div>
    </div>

    <div class="card session-card">
      <div class="session-top">
        <div>
          <h3 class="session-title">${esc(dayObj.day)} · ${esc(dayObj.sessionLabel)}</h3>
          <p class="session-activity">${esc(dayObj.activity)}</p>
        </div>
        <span class="duration-badge">${esc(dayObj.duration)}</span>
      </div>

      <div class="progress-row">
        <div class="progress-meta">
          <span>إنجاز اليوم</span>
          <span class="tabular">${toAr(comp.done)} من ${toAr(comp.total)} (${toAr(comp.pct)}٪)</span>
        </div>
        <div class="progress-track" aria-hidden="true">
          <div class="progress-fill" style="width:${comp.pct}%"></div>
        </div>
      </div>

      ${
        dayObj.type === "gym"
          ? `<div class="warmup-box"><strong>${esc(PROGRAM_META.warmup.title)}:</strong> ${esc(PROGRAM_META.warmup.text)}</div>`
          : ""
      }

      <div class="filter-strip" style="padding-bottom:0">
        <button type="button" class="filter-chip ${state.todayFilter === "all" ? "is-active" : ""}" data-action="today-filter" data-val="all">كل تمارين اليوم (${toAr(dayObj.exerciseIds.length)})</button>
        <button type="button" class="filter-chip ${state.todayFilter === "daily" ? "is-active" : ""}" data-action="today-filter" data-val="daily">البلوك اليومي فقط (٥)</button>
        <button type="button" class="filter-chip" data-action="mark-day-done">${comp.done === comp.total ? "إلغاء اكتمال اليوم" : "إكمال اليوم كاملاً"}</button>
      </div>
    </div>

    <div class="session-list">
      ${checklistHTML}
    </div>

    <div class="card card-compact" style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap">
      <div>
        <strong style="font-size:0.9rem;color:var(--primary-ink)">تذكير الأمان</strong>
        <p style="margin:2px 0 0;font-size:0.8rem;color:var(--ink-muted)">ابدأ بالرجل اليمين دائماً، ولا تزد تكرارات الشمال عنها.</p>
      </div>
      <button type="button" class="btn btn-soft btn-sm" data-action="goto-view" data-view="safety">القواعد والعلامات الحمراء</button>
    </div>
  `;

  document.getElementById("topbar-sub").textContent = `خطة ٨ أسابيع · الأسبوع ${toAr(week)}`;
}

/* ---------- VIEW 2: All 19 Exercise Cards ---------- */
function renderExercisesView() {
  const el = document.getElementById("view-exercises");
  const filter = state.exerciseFilter;
  const q = state.exerciseSearch.trim().toLowerCase();

  const filtered = EXERCISES.filter((ex) => {
    const matchGroup = filter === "all" || ex.groups.includes(filter);
    const matchSearch =
      !q ||
      ex.nameAr.toLowerCase().includes(q) ||
      ex.nameEn.toLowerCase().includes(q) ||
      ex.targetMuscles.toLowerCase().includes(q) ||
      ex.cue.toLowerCase().includes(q);
    return matchGroup && matchSearch;
  });

  const filters = [
    { key: "all", label: "الكل (١٩)" },
    { key: "gym1", label: "جيم ١ (٩)" },
    { key: "gym2", label: "جيم ٢ (٩)" },
    { key: "gym3", label: "جيم ٣ (٩)" },
    { key: "daily", label: "البلوك اليومي (٥)" },
    { key: "neck", label: "الرقبة والكتف (٥)" },
  ];

  el.innerHTML = `
    <div class="page-head">
      <h1 class="page-title">بطاقات التمارين (١–١٩)</h1>
      <p class="page-lead">كل تمرين موضح برسم تشريحي، التكرار، التمبو، الأخطاء الشائعة، ومعيار التدرج كما ورد في الدليل.</p>
    </div>

    <div class="search-box">
      <span class="search-icon">${ICONS.search}</span>
      <input id="exercise-search-input"
        type="search"
        class="search-input"
        placeholder="ابحث باسم التمرين أو العضلة..."
        value="${esc(state.exerciseSearch)}"
        aria-label="ابحث في التمارين" />
    </div>

    <div class="filter-strip" role="group" aria-label="تصفية التمارين">
      ${filters
        .map(
          (f) => `<button type="button" class="filter-chip ${filter === f.key ? "is-active" : ""}" data-action="set-ex-filter" data-filter="${f.key}">${f.label}</button>`
        )
        .join("")}
    </div>

    <div class="exercise-list">
      ${
        filtered.length
          ? filtered.map((ex) => renderExerciseCardHTML(ex)).join("")
          : `<div class="card" style="text-align:center;color:var(--ink-muted)">لا توجد تمارين مطابقة للبحث.</div>`
      }
    </div>
  `;

  const searchInput = document.getElementById("exercise-search-input");
  if (searchInput) {
    searchInput.addEventListener("input", (e) => {
      state.exerciseSearch = e.target.value;
      const caret = e.target.selectionStart;
      renderExercisesView();
      const next = document.getElementById("exercise-search-input");
      if (next) {
        next.focus();
        next.setSelectionRange(caret, caret);
      }
    });
  }
}

/* ---------- VIEW 3: Timer (Hold, Rest, Breathing) ---------- */
const timerRuntime = {
  running: false,
  intervalId: null,
  remaining: 20,
  total: 20,
  prepRemaining: 0,
  inPrep: false,
  customLabel: "",
  breathTotalElapsed: 0,
  breathPhase: "inhale", // inhale (4s) | exhale (6s)
  breathPhaseSec: 4,
};

function ensureAudioContext() {
  if (!window.__pnAudioCtx) {
    const AC = window.AudioContext || window.webkitAudioContext;
    if (AC) window.__pnAudioCtx = new AC();
  }
  if (window.__pnAudioCtx && window.__pnAudioCtx.state === "suspended") {
    window.__pnAudioCtx.resume().catch(() => {});
  }
  return window.__pnAudioCtx;
}

function playTone(freq = 660, durationMs = 180, volume = 0.08) {
  if (!state.timer.soundEnabled) return;
  try {
    const ctx = ensureAudioContext();
    if (!ctx) return;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = "sine";
    osc.frequency.value = freq;
    gain.gain.setValueAtTime(0.001, ctx.currentTime);
    gain.gain.exponentialRampToValueAtTime(volume, ctx.currentTime + 0.02);
    gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + durationMs / 1000);
    osc.connect(gain);
    gain.connect(ctx.destination);
    osc.start();
    osc.stop(ctx.currentTime + durationMs / 1000 + 0.03);
  } catch {}
}

function buzz(pattern = [80]) {
  try {
    if (navigator.vibrate) navigator.vibrate(pattern);
  } catch {}
}

async function requestWakeLock() {
  try {
    if ("wakeLock" in navigator && !wakeLock) {
      wakeLock = await navigator.wakeLock.request("screen");
      wakeLock.addEventListener("release", () => { wakeLock = null; });
    }
  } catch {}
}

async function releaseWakeLock() {
  try {
    if (wakeLock) {
      await wakeLock.release();
      wakeLock = null;
    }
  } catch {}
}

function formatSec(sec) {
  const s = Math.max(0, Math.ceil(sec));
  const m = Math.floor(s / 60);
  const r = s % 60;
  if (m > 0) return `${toAr(m)}:${toAr(String(r).padStart(2, "0"))}`;
  return `${toAr(r)}`;
}

function stopTimerInterval() {
  if (timerRuntime.intervalId) {
    clearInterval(timerRuntime.intervalId);
    timerRuntime.intervalId = null;
  }
  timerRuntime.running = false;
  releaseWakeLock();
}

function resetTimer(newDuration = state.timer.duration) {
  stopTimerInterval();
  state.timer.duration = newDuration;
  timerRuntime.total = newDuration;
  timerRuntime.remaining = newDuration;
  timerRuntime.inPrep = false;
  timerRuntime.prepRemaining = 0;
  timerRuntime.breathTotalElapsed = 0;
  timerRuntime.breathPhase = "inhale";
  timerRuntime.breathPhaseSec = 4;
  saveState();
  updateTimerUI();
}

function startTimer() {
  ensureAudioContext();
  if (timerRuntime.running) return;
  if (timerRuntime.remaining <= 0) {
    timerRuntime.remaining = timerRuntime.total;
    timerRuntime.breathTotalElapsed = 0;
    timerRuntime.breathPhase = "inhale";
    timerRuntime.breathPhaseSec = 4;
  }
  timerRuntime.running = true;
  if (state.timer.prepEnabled && timerRuntime.remaining === timerRuntime.total && state.timer.mode === "hold") {
    timerRuntime.inPrep = true;
    timerRuntime.prepRemaining = 3;
    playTone(440, 120, 0.06);
  } else {
    playTone(587, 140, 0.07);
  }
  requestWakeLock();
  updateTimerUI();

  timerRuntime.intervalId = setInterval(() => {
    if (timerRuntime.inPrep) {
      timerRuntime.prepRemaining -= 1;
      if (timerRuntime.prepRemaining <= 0) {
        timerRuntime.inPrep = false;
        playTone(880, 220, 0.09);
        buzz([100]);
      } else {
        playTone(440, 100, 0.05);
      }
      updateTimerUI();
      return;
    }

    timerRuntime.remaining -= 1;

    if (state.timer.mode === "breathing") {
      timerRuntime.breathTotalElapsed += 1;
      const cyclePos = timerRuntime.breathTotalElapsed % 10; // 4s inhale + 6s exhale
      if (cyclePos < 4) {
        if (cyclePos === 0 && timerRuntime.remaining > 0) playTone(528, 180, 0.06);
        timerRuntime.breathPhase = "inhale";
        timerRuntime.breathPhaseSec = 4 - cyclePos;
      } else {
        if (cyclePos === 4 && timerRuntime.remaining > 0) playTone(396, 180, 0.05);
        timerRuntime.breathPhase = "exhale";
        timerRuntime.breathPhaseSec = 10 - cyclePos;
      }
    } else if (timerRuntime.remaining <= 3 && timerRuntime.remaining > 0) {
      playTone(520, 90, 0.05);
    }

    if (timerRuntime.remaining <= 0) {
      timerRuntime.remaining = 0;
      stopTimerInterval();
      playTone(784, 240, 0.1);
      setTimeout(() => playTone(1046, 300, 0.1), 220);
      buzz([120, 80, 180]);
      showToast("اكتمل الوقت — أحسنت!");
    }
    updateTimerUI();
  }, 1000);
}

function updateTimerUI() {
  const ring = document.getElementById("timer-ring-fg");
  const display = document.getElementById("timer-display");
  const phaseEl = document.getElementById("timer-phase");
  const subEl = document.getElementById("timer-sub");
  const startBtn = document.getElementById("timer-start-btn");
  const orb = document.getElementById("breath-orb");
  if (!ring || !display) return;

  const r = 100;
  const circ = 2 * Math.PI * r;
  ring.setAttribute("stroke-dasharray", String(circ));

  const isBreath = state.timer.mode === "breathing";
  ring.classList.toggle("is-breath", isBreath && !timerRuntime.inPrep);
  ring.classList.toggle("is-prep", timerRuntime.inPrep);
  phaseEl.classList.toggle("is-breath", isBreath);

  if (timerRuntime.inPrep) {
    phaseEl.textContent = "استعد للوضعية الصحيحة...";
    display.textContent = toAr(timerRuntime.prepRemaining);
    subEl.textContent = timerRuntime.customLabel || "البداية خلال ثوانٍ";
    ring.setAttribute("stroke-dashoffset", String(circ * (1 - timerRuntime.prepRemaining / 3)));
    if (orb) orb.style.transform = "scale(0.75)";
  } else if (isBreath) {
    const isIn = timerRuntime.breathPhase === "inhale";
    phaseEl.textContent = timerRuntime.running
      ? isIn
        ? "شهيق هادئ من الأنف (وسّع الضلوع)"
        : "زفير طويل ومريح"
      : "تنفس حجابي · ٤ شهيق / ٦ زفير";
    display.textContent = timerRuntime.running ? toAr(timerRuntime.breathPhaseSec) : formatSec(timerRuntime.remaining);
    subEl.textContent = `المتبقي من الجلسة: ${formatSec(timerRuntime.remaining)}`;
    const pct = timerRuntime.total ? timerRuntime.remaining / timerRuntime.total : 0;
    ring.setAttribute("stroke-dashoffset", String(circ * (1 - pct)));
    if (orb) {
      orb.style.transition = timerRuntime.running ? (isIn ? "transform 4s ease-out" : "transform 6s ease-in-out") : "transform 0.4s ease";
      orb.style.transform = timerRuntime.running && isIn ? "scale(1.08)" : "scale(0.74)";
    }
  } else {
    phaseEl.textContent =
      timerRuntime.customLabel ||
      (state.timer.mode === "hold" ? "مؤقت الثبات" : "مؤقت الراحة");
    display.textContent = formatSec(timerRuntime.remaining);
    subEl.textContent = timerRuntime.remaining >= 60 ? "دقيقة : ثانية" : "ثانية";
    const pct = timerRuntime.total ? timerRuntime.remaining / timerRuntime.total : 0;
    ring.setAttribute("stroke-dashoffset", String(circ * (1 - pct)));
    if (orb) orb.style.transform = "scale(0)";
  }

  if (startBtn) {
    startBtn.textContent = timerRuntime.running
      ? "إيقاف مؤقت"
      : timerRuntime.remaining > 0 && timerRuntime.remaining < timerRuntime.total
      ? "متابعة"
      : "ابدأ";
  }
}

function renderTimerView() {
  const el = document.getElementById("view-timer");
  const mode = state.timer.mode;

  const holdPresets = [
    { sec: 10, label: "١٠ ث · الرقبة" },
    { sec: 20, label: "٢٠ ث · بلانك" },
    { sec: 30, label: "٣٠ ث · إطالة" },
    { sec: 45, label: "٤٥ ث" },
    { sec: 60, label: "٦٠ ث" },
  ];
  const restPresets = [
    { sec: 30, label: "٣٠ ث" },
    { sec: 45, label: "٤٥ ث" },
    { sec: 60, label: "٦٠ ث" },
    { sec: 90, label: "٩٠ ث" },
    { sec: 120, label: "١٢٠ ث" },
  ];
  const breathPresets = [
    { sec: 60, label: "١ دقيقة" },
    { sec: 120, label: "٢ دقيقة (الخطة)" },
    { sec: 180, label: "٣ دقائق" },
  ];
  const presets = mode === "hold" ? holdPresets : mode === "rest" ? restPresets : breathPresets;

  el.innerHTML = `
    <div class="page-head">
      <h1 class="page-title">المؤقت العلاجي</h1>
      <p class="page-lead">مؤقت للثبات (البلانك، تثبيت الرقبة، إطالة QL)، الراحة بين المجموعات، وإرشاد التنفس الحجابي (٤/٦ ثوانٍ).</p>
    </div>

    <div class="timer-tabs" role="tablist" aria-label="وضع المؤقت">
      <button type="button" class="timer-tab ${mode === "hold" ? "is-active" : ""}" data-action="timer-mode" data-mode="hold" role="tab" aria-selected="${mode === "hold"}">ثبات</button>
      <button type="button" class="timer-tab ${mode === "rest" ? "is-active" : ""}" data-action="timer-mode" data-mode="rest" role="tab" aria-selected="${mode === "rest"}">راحة</button>
      <button type="button" class="timer-tab ${mode === "breathing" ? "is-active" : ""}" data-action="timer-mode" data-mode="breathing" role="tab" aria-selected="${mode === "breathing"}">تنفس حجابي</button>
    </div>

    <div class="card timer-card">
      <div class="timer-ring-wrap">
        <div id="breath-orb" class="breath-orb"></div>
        <svg class="timer-ring-svg" viewBox="0 0 220 220" aria-hidden="true">
          <circle class="timer-ring-bg" cx="110" cy="110" r="100" />
          <circle id="timer-ring-fg" class="timer-ring-fg" cx="110" cy="110" r="100" />
        </svg>
        <div class="timer-center">
          <span id="timer-phase" class="timer-phase"></span>
          <span id="timer-display" class="timer-display tabular"></span>
          <span id="timer-sub" class="timer-sub tabular"></span>
        </div>
      </div>

      <div class="presets-row">
        ${presets
          .map(
            (p) => `<button type="button" class="preset-btn ${state.timer.duration === p.sec ? "is-active" : ""}" data-action="timer-preset" data-seconds="${p.sec}">${p.label}</button>`
          )
          .join("")}
      </div>

      <div class="presets-row">
        <button type="button" class="btn btn-secondary btn-sm" data-action="timer-adjust" data-delta="-5">− ٥ ثوانٍ</button>
        <button type="button" class="btn btn-secondary btn-sm" data-action="timer-adjust" data-delta="5">+ ٥ ثوانٍ</button>
      </div>

      <div class="timer-controls">
        <button type="button" id="timer-start-btn" class="btn btn-primary" data-action="timer-toggle">ابدأ</button>
        <button type="button" class="btn btn-secondary" data-action="timer-reset">إعادة</button>
      </div>

      <div class="timer-options">
        <button type="button" class="toggle-chip ${state.timer.prepEnabled ? "is-on" : ""}" data-action="timer-toggle-prep">
          ${state.timer.prepEnabled ? "✓" : "○"} عداد استعداد ٣ ثوانٍ
        </button>
        <button type="button" class="toggle-chip ${state.timer.soundEnabled ? "is-on" : ""}" data-action="timer-toggle-sound">
          ${state.timer.soundEnabled ? "✓" : "○"} تنبيه صوتي
        </button>
      </div>
    </div>

    ${
      mode === "breathing"
        ? `<div class="card card-compact">
            <strong style="color:var(--breath);font-size:0.9rem">تعليمات التنفس الحجابي (تمرين ١٩)</strong>
            <p style="margin:4px 0 0;font-size:0.86rem;color:var(--ink-secondary)">${esc(EXERCISE_MAP[19].how)}</p>
          </div>`
        : `<div class="card card-compact">
            <strong style="color:var(--primary-ink);font-size:0.88rem">قراءة التمبو (القاعدة الذهبية ٣)</strong>
            <p style="margin:4px 0 0;font-size:0.85rem;color:var(--ink-secondary)">${esc(GOLDEN_RULES[2])}</p>
          </div>`
    }
  `;

  updateTimerUI();
}

/* ---------- VIEW 4: Progress Log, Schedule, Pain, Metrics, Notes ---------- */
function getRecentPainWarning() {
  const si = state.painLog.si_left || {};
  const w = state.activeWeek;
  const cur = Number(si[w]);
  const prev = Number(si[w - 1]);
  if (si[w] !== undefined && si[w] !== "" && cur >= 7) {
    return "تنبيه قاعدة الألم (٢٤ ساعة): سجّلت درجة ألم مرتفعة في المفصل الحرقفي الشمال. إذا استمر الألم لأكثر من ٢٤ ساعة، خفف الأوزان بنسبة ٣٠٪ في الأسبوع التالي وراجع المختص عند اللزوم.";
  }
  if (w > 1 && si[w] !== "" && si[w - 1] !== "" && cur - prev >= 2) {
    return "تنبيه قاعدة الألم (٢٤ ساعة): زاد ألم المفصل الحرقفي الشمال مقارنة بالأسبوع السابق. راقب الألم وإذا استمر لأكثر من ٢٤ ساعة خفف الأوزان بنسبة ٣٠٪ في الأسبوع التالي.";
  }
  return "";
}

function renderLogView() {
  const el = document.getElementById("view-log");
  const tab = state.logTab;

  const tabs = [
    { key: "schedule", label: "الجدول والتدرج" },
    { key: "strength", label: "سجل القوة" },
    { key: "daily", label: "البلوك اليومي" },
    { key: "pain", label: "مؤشر الألم" },
    { key: "baseline", label: "القياسات" },
    { key: "notes", label: "ملاحظات الطبيب" },
  ];

  let bodyHTML = "";

  if (tab === "schedule") {
    bodyHTML = `
      <div class="card card-compact">
        <h3 style="margin:0 0 6px;font-size:0.98rem;color:var(--primary-ink)">الجدول الأسبوعي المتكامل</h3>
        <p style="margin:0 0 10px;font-size:0.84rem;color:var(--ink-secondary)">${esc(PROGRAM_META.scheduleNote)}</p>
        <div style="display:flex;flex-direction:column;gap:8px">
          ${WEEKLY_SCHEDULE.map(
            (d) => `
            <div style="background:var(--bg);border:1px solid var(--border);border-radius:12px;padding:10px 12px;display:flex;flex-direction:column;gap:3px">
              <div style="display:flex;justify-content:space-between;align-items:center;gap:8px">
                <strong style="font-size:0.92rem;color:var(--ink)">${esc(d.day)}</strong>
                <span class="pill ${d.type === "gym" ? "" : "pill-neutral"}" style="font-size:0.74rem;padding:2px 9px">${esc(d.duration)}</span>
              </div>
              <p style="margin:0;font-size:0.84rem;color:var(--ink-secondary);line-height:1.5">${esc(d.activity)}</p>
            </div>`
          ).join("")}
        </div>
      </div>

      <div class="card card-compact">
        <h3 style="margin:0 0 8px;font-size:0.98rem;color:var(--primary-ink)">توزيع التمارين حسب أيام التدريب</h3>
        <div style="display:flex;flex-direction:column;gap:8px">
          ${[
            { label: "جيم ١", ids: TRAINING_GROUPS.gym1.ids },
            { label: "جيم ٢", ids: TRAINING_GROUPS.gym2.ids },
            { label: "جيم ٣", ids: TRAINING_GROUPS.gym3.ids },
            { label: "البلوك اليومي", ids: TRAINING_GROUPS.daily.ids },
          ]
            .map(
              (g) => `
              <div style="background:var(--bg);border:1px solid var(--border);border-radius:12px;padding:10px 12px">
                <strong style="display:block;font-size:0.88rem;color:var(--primary-ink);margin-bottom:3px">${esc(g.label)}</strong>
                <p style="margin:0;font-size:0.83rem;color:var(--ink-secondary);line-height:1.55">${g.ids.map((id) => esc(EXERCISE_MAP[id].nameAr)).join(" · ")}</p>
              </div>`
            )
            .join("")}
        </div>
      </div>

      <div class="card card-compact">
        <h3 style="margin:0 0 4px;font-size:0.98rem;color:var(--primary-ink)">${esc(PROGRESSION_PROTOCOL.title)}</h3>
        <p style="margin:0 0 10px;font-size:0.84rem;color:var(--ink-secondary)">${esc(PROGRESSION_PROTOCOL.subtitle)}</p>
        <div style="display:flex;flex-direction:column;gap:8px">
          ${PROGRESSION_PROTOCOL.rows
            .map(
              (r) => `
              <div style="background:var(--surface-sage);border:1px solid #cfe0da;border-radius:12px;padding:10px 12px;display:flex;flex-direction:column;gap:3px">
                <strong style="font-size:0.88rem;color:var(--primary-ink)">${esc(r.label)}</strong>
                <p style="margin:0;font-size:0.84rem;color:var(--ink-secondary);line-height:1.5">${esc(r.load)}</p>
                <p style="margin:2px 0 0;font-size:0.8rem;color:var(--primary-ink);font-weight:600">المؤشر: ${esc(r.indicator)}</p>
              </div>`
            )
            .join("")}
        </div>
      </div>
    `;
  } else if (tab === "strength") {
    bodyHTML = `
      <div class="card card-compact">
        <h3 style="margin:0 0 4px;font-size:0.98rem;color:var(--primary-ink)">سجل التدريب الأسبوعي</h3>
        <p style="margin:0 0 10px;font-size:0.84rem;color:var(--ink-secondary)">سجّل الوزن × التكرار في كل خانة، مثال: ٢٠×١٠. يُحفظ تلقائياً على جهازك.</p>
        <div class="table-scroll">
          <table class="data-table">
            <thead>
              <tr>
                <th class="sticky-col">التمرين</th>
                ${Array.from({ length: 8 }, (_, i) => `<th>أ${toAr(i + 1)}</th>`).join("")}
              </tr>
            </thead>
            <tbody>
              ${STRENGTH_LOG_EXERCISES.map((id) => {
                const ex = EXERCISE_MAP[id];
                return `
                  <tr>
                    <td class="sticky-col">${esc(ex.nameAr)}</td>
                    ${Array.from({ length: 8 }, (_, i) => {
                      const w = i + 1;
                      const val = state.strengthLog?.[id]?.[w] || "";
                      return `<td><input type="text" class="cell-input" placeholder="—" value="${esc(val)}" data-action="strength-input" data-ex-id="${id}" data-week="${w}" aria-label="${esc(ex.nameAr)} أسبوع ${toAr(w)}" /></td>`;
                    }).join("")}
                  </tr>`;
              }).join("")}
            </tbody>
          </table>
        </div>
      </div>
    `;
  } else if (tab === "daily") {
    const w = state.activeWeek;
    bodyHTML = `
      <div class="card card-compact">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px;flex-wrap:wrap">
          <h3 style="margin:0;font-size:0.98rem;color:var(--primary-ink)">متابعة البلوك اليومي · الأسبوع ${toAr(w)}</h3>
          <span class="pill pill-neutral">ضع علامة ✓ عند الإنجاز</span>
        </div>
        <div class="week-strip" style="margin-bottom:8px">
          ${Array.from({ length: 8 }, (_, i) => `<button type="button" class="week-btn ${w === i + 1 ? "is-active" : ""}" style="min-width:46px;min-height:40px" data-action="set-week" data-week="${i + 1}"><span class="wk-num">أ${toAr(i + 1)}</span></button>`).join("")}
        </div>
        <div class="table-scroll">
          <table class="data-table">
            <thead>
              <tr>
                <th class="sticky-col">التمرين</th>
                ${DAY_KEYS.map((d) => `<th style="text-align:center">${esc(d.label)}</th>`).join("")}
              </tr>
            </thead>
            <tbody>
              ${DAILY_LOG_EXERCISES.map((id) => {
                const ex = EXERCISE_MAP[id];
                return `
                  <tr>
                    <td class="sticky-col">${esc(ex.nameAr)}</td>
                    ${DAY_KEYS.map((d) => {
                      const done = Boolean(state.dailyGrid?.[w]?.[id]?.[d.key]);
                      return `<td style="text-align:center"><button type="button" class="cell-check ${done ? "is-done" : ""}" data-action="toggle-daily-cell" data-week="${w}" data-ex-id="${id}" data-day="${d.key}" aria-pressed="${done}" aria-label="${esc(ex.nameAr)} ${esc(d.label)}">✓</button></td>`;
                    }).join("")}
                  </tr>`;
              }).join("")}
            </tbody>
          </table>
        </div>
      </div>
    `;
  } else if (tab === "pain") {
    const warn = getRecentPainWarning();
    const areas = [
      { key: "si_left", label: "المفصل الحرقفي الشمال" },
      { key: "neck_left", label: "الرقبة والكتف الشمال" },
    ];
    bodyHTML = `
      ${warn ? `<div class="pain-alert" role="alert">${warn}</div>` : ""}
      <div class="card card-compact">
        <h3 style="margin:0 0 4px;font-size:0.98rem;color:var(--primary-ink)">مؤشر الألم بعد التمرين (٠ = لا ألم · ١٠ = ألم شديد)</h3>
        <p style="margin:0 0 10px;font-size:0.84rem;color:var(--ink-secondary)">${esc(GOLDEN_RULES[3])}</p>
        <div class="table-scroll">
          <table class="data-table">
            <thead>
              <tr>
                <th class="sticky-col">المنطقة</th>
                ${Array.from({ length: 8 }, (_, i) => `<th style="text-align:center">أ${toAr(i + 1)}</th>`).join("")}
              </tr>
            </thead>
            <tbody>
              ${areas
                .map(
                  (a) => `
                  <tr>
                    <td class="sticky-col">${esc(a.label)}</td>
                    ${Array.from({ length: 8 }, (_, i) => {
                      const w = i + 1;
                      const val = state.painLog?.[a.key]?.[w] ?? "";
                      return `<td style="text-align:center"><input type="number" min="0" max="10" step="1" class="pain-cell tabular" value="${esc(val)}" placeholder="—" data-action="pain-input" data-area="${a.key}" data-week="${w}" aria-label="${esc(a.label)} أسبوع ${toAr(w)}" /></td>`;
                    }).join("")}
                  </tr>`
                )
                .join("")}
            </tbody>
          </table>
        </div>
      </div>
    `;
  } else if (tab === "baseline") {
    bodyHTML = `
      <div class="card card-compact">
        <h3 style="margin:0 0 8px;font-size:0.98rem;color:var(--primary-ink)">القياسات الأولية والتقييم الدوري</h3>
        <div class="table-scroll">
          <table class="data-table">
            <thead>
              <tr>
                <th class="sticky-col">القياس الوظيفي</th>
                <th>اليوم الأول</th>
                <th>الأسبوع ٤</th>
                <th>الأسبوع ٨</th>
              </tr>
            </thead>
            <tbody>
              ${BASELINE_METRICS.map((m) => {
                const itype = m.type === "date" ? "date" : "number";
                const extra = m.type === "pain" ? `min="0" max="10"` : "";
                return `
                  <tr>
                    <td class="sticky-col">${esc(m.label)}</td>
                    ${["day1", "week4", "week8"]
                      .map((col) => {
                        const val = state.baseline?.[m.id]?.[col] || "";
                        return `<td><input type="${itype}" ${extra} class="cell-input ${m.type === "date" ? "cell-input-wide" : ""}" value="${esc(val)}" data-action="baseline-input" data-metric="${m.id}" data-col="${col}" aria-label="${esc(m.label)}" /></td>`;
                      })
                      .join("")}
                  </tr>`;
              }).join("")}
            </tbody>
          </table>
        </div>
      </div>
    `;
  } else if (tab === "notes") {
    const notesHTML = state.clinicianNotes.length
      ? state.clinicianNotes
          .map(
            (n) => `
            <div class="note-entry">
              <div class="note-entry-head">
                <strong>${esc(n.examiner || "زيارة متابعة")} · ${esc(n.date || "—")}</strong>
                <button type="button" class="btn-link-soft" style="color:var(--danger);border-color:var(--danger-border);min-height:34px" data-action="delete-note" data-id="${esc(n.id)}">حذف</button>
              </div>
              ${n.assessment ? `<div style="font-size:0.86rem"><strong>التقييم الإكلينيكي:</strong> ${esc(n.assessment)}</div>` : ""}
              ${n.changes ? `<div style="font-size:0.86rem"><strong>التعديلات المعتمدة:</strong> ${esc(n.changes)}</div>` : ""}
            </div>`
          )
          .join("")
      : `<p class="section-sub">لا توجد ملاحظات مسجلة بعد.</p>`;

    bodyHTML = `
      <div class="card">
        <h3 style="margin:0 0 10px;font-size:0.98rem;color:var(--primary-ink)">ملاحظات الطبيب / الأخصائي المتابع</h3>
        <form id="clinician-note-form" style="display:flex;flex-direction:column;gap:10px;margin-bottom:14px">
          <div class="tracker-inputs">
            <div class="field">
              <label for="note-date">التاريخ</label>
              <input id="note-date" name="date" type="date" />
            </div>
            <div class="field">
              <label for="note-examiner">اسم الفاحص</label>
              <input id="note-examiner" name="examiner" type="text" placeholder="اسم الطبيب / الأخصائي" />
            </div>
          </div>
          <div class="field">
            <label for="note-assessment">التقييم الإكلينيكي</label>
            <textarea id="note-assessment" name="assessment" rows="2" placeholder="نتائج الفحص أو قياس فرق الطول..."></textarea>
          </div>
          <div class="field">
            <label for="note-changes">التعديلات المعتمدة على الخطة</label>
            <textarea id="note-changes" name="changes" rows="2" placeholder="أي تعديل أو توصية من المختص..."></textarea>
          </div>
          <button type="submit" class="btn btn-primary btn-block">حفظ الملاحظة</button>
        </form>
        <div style="display:flex;flex-direction:column;gap:10px">${notesHTML}</div>
      </div>
    `;
  }

  el.innerHTML = `
    <div class="page-head">
      <h1 class="page-title">السجل والتدرج (٨ أسابيع)</h1>
      <p class="page-lead">كل بياناتك تُحفظ محلياً على جهازك وتعمل بالكامل دون إنترنت.</p>
    </div>

    <div class="log-tabs" role="tablist" aria-label="أقسام السجل">
      ${tabs
        .map(
          (t) => `<button type="button" class="filter-chip ${tab === t.key ? "is-active" : ""}" data-action="set-log-tab" data-tab="${t.key}" role="tab" aria-selected="${tab === t.key}">${t.label}</button>`
        )
        .join("")}
    </div>

    ${bodyHTML}

    <div class="card card-compact">
      <h3 style="margin:0 0 8px;font-size:0.92rem;color:var(--ink)">إدارة البيانات والنسخ الاحتياطي</h3>
      <div class="actions-row">
        <button type="button" class="btn btn-secondary btn-sm" data-action="export-data">تصدير نسخة JSON</button>
        <label class="btn btn-secondary btn-sm" style="cursor:pointer">
          استيراد نسخة
          <input type="file" id="import-data-input" accept="application/json" style="display:none" />
        </label>
        <button type="button" class="btn btn-secondary btn-sm" data-action="print-page">طباعة</button>
        <button type="button" class="btn btn-danger-outline btn-sm" data-action="reset-data">مسح السجل</button>
      </div>
    </div>
  `;

  const noteForm = document.getElementById("clinician-note-form");
  if (noteForm) {
    noteForm.addEventListener("submit", (e) => {
      e.preventDefault();
      const fd = new FormData(noteForm);
      const entry = {
        id: String(Date.now()),
        date: String(fd.get("date") || "").trim(),
        examiner: String(fd.get("examiner") || "").trim(),
        assessment: String(fd.get("assessment") || "").trim(),
        changes: String(fd.get("changes") || "").trim(),
      };
      if (!entry.assessment && !entry.changes && !entry.examiner) {
        showToast("أدخل تفاصيل الملاحظة أولاً");
        return;
      }
      state.clinicianNotes.unshift(entry);
      saveState();
      showToast("تم حفظ ملاحظة الطبيب");
      renderLogView();
    });
  }

  const importInput = document.getElementById("import-data-input");
  if (importInput) {
    importInput.addEventListener("change", async (e) => {
      const file = e.target.files?.[0];
      if (!file) return;
      try {
        const text = await file.text();
        const data = JSON.parse(text);
        if (!data || typeof data !== "object") throw new Error("invalid");
        state = { ...defaultState(), ...data };
        saveState();
        showToast("تم استيراد النسخة الاحتياطية بنجاح");
        renderAll();
      } catch {
        showToast("ملف النسخة غير صالح");
      }
    });
  }
}

/* ---------- VIEW 5: Safety, Rules, Diagnosis & Android Install ---------- */
function renderSafetyView() {
  const el = document.getElementById("view-safety");
  const isStandalone = window.matchMedia("(display-mode: standalone)").matches || window.navigator.standalone === true;

  el.innerHTML = `
    <div class="page-head">
      <h1 class="page-title">السلامة والقواعد الإكلينيكية</h1>
      <p class="page-lead">التنبيه الإكلينيكي، العلامات الحمراء، الممنوعات، القواعد الذهبية، وإعداد التطبيق على أندرويد.</p>
    </div>

    ${renderDisclaimerCard()}

    <section class="danger-card" aria-labelledby="red-flags-title">
      <h3 id="red-flags-title">${esc(RED_FLAGS.title)}</h3>
      <ul class="clean-list">
        ${RED_FLAGS.items.map((item) => `<li>${esc(item)}</li>`).join("")}
      </ul>
    </section>

    <section class="card">
      <h3 style="margin:0 0 8px;font-size:0.98rem;color:var(--primary-ink)">متى تعود للطبيب المتابع؟</h3>
      <ul class="clean-list">
        ${WHEN_TO_SEE_DOCTOR.map((item) => `<li>${esc(item)}</li>`).join("")}
      </ul>
    </section>

    <section class="card">
      <h3 style="margin:0 0 10px;font-size:0.98rem;color:var(--danger)">${esc(CONTRAINDICATIONS.title)}</h3>
      <div class="contra-grid">
        ${CONTRAINDICATIONS.items.map((item) => `<div class="contra-item"><span aria-hidden="true">✕</span><span>${esc(item)}</span></div>`).join("")}
      </div>
      <p style="margin:10px 0 0;font-size:0.84rem;color:var(--ink-muted)">${esc(CONTRAINDICATIONS.footer)}</p>
    </section>

    <section class="card">
      <h3 style="margin:0 0 10px;font-size:0.98rem;color:var(--primary-ink)">القواعد الذهبية قبل البدء</h3>
      <ol class="rules-list">
        ${GOLDEN_RULES.map(
          (r, idx) => `<li><span class="rule-num tabular">${toAr(idx + 1)}</span><span>${esc(r)}</span></li>`
        ).join("")}
      </ol>
    </section>

    <section class="card">
      <h3 style="margin:0 0 6px;font-size:0.98rem;color:var(--primary-ink)">${esc(PROGRAM_META.diagnosisTitle)}</h3>
      <p style="margin:0 0 12px;font-size:0.9rem;color:var(--ink-secondary)">${esc(PROGRAM_META.diagnosisText)}</p>

      <h4 style="margin:0 0 8px;font-size:0.92rem;color:var(--ink)">${esc(PROGRAM_META.legLengthTest.title)}</h4>
      <div class="table-scroll">
        <table class="data-table" style="min-width:340px">
          <thead><tr><th>النوع</th><th>المعنى والقرار</th></tr></thead>
          <tbody>
            ${PROGRAM_META.legLengthTest.rows
              .map((r) => `<tr><td style="font-weight:700;white-space:nowrap">${esc(r.type)}</td><td>${esc(r.meaning)}</td></tr>`)
              .join("")}
          </tbody>
        </table>
      </div>
    </section>

    <section class="install-card">
      <h3>تثبيت التطبيق على أندرويد (يعمل دون إنترنت)</h3>
      ${
        isStandalone
          ? `<p>التطبيق مثبّت حالياً ويعمل بوضع التطبيق المستقل مع دعم كامل دون اتصال بالإنترنت.</p>`
          : deferredInstallPrompt
          ? `<p>يمكنك تثبيت البرنامج الآن على الشاشة الرئيسية لجهازك ليفتح كتطبيق مستقل ويعمل دون إنترنت بعد التحميل الأول.</p>
             <button type="button" class="btn btn-primary btn-block" data-action="install-pwa">${ICONS.download}<span>تثبيت التطبيق الآن</span></button>`
          : `<p>افتح التطبيق في متصفح Chrome على أندرويد ← اضغط قائمة النقاط الثلاث (⋮) ← اختر <strong>«تثبيت التطبيق»</strong> أو <strong>«الإضافة إلى الشاشة الرئيسية»</strong>. بعد أول فتح سيُحفظ كل المحتوى والرسوم والخطوط للعمل دون إنترنت.</p>`
      }
      <p style="font-size:0.8rem;color:var(--ink-muted)">حالة الاتصال: <strong>${navigator.onLine ? "متصل" : "غير متصل (يعمل من الذاكرة المحلية)"}</strong> · خدمة العمل دون إنترنت: <strong>${"serviceWorker" in navigator ? "مدعومة" : "غير مدعومة"}</strong></p>
    </section>
  `;
}

/* ---------- Navigation & Modals ---------- */
function switchView(viewName) {
  const valid = ["today", "exercises", "timer", "log", "safety"];
  if (!valid.includes(viewName)) return;
  state.activeView = viewName;
  saveState();

  document.querySelectorAll(".view").forEach((sec) => {
    sec.classList.toggle("is-active", sec.id === `view-${viewName}`);
  });
  document.querySelectorAll(".nav-btn").forEach((btn) => {
    const act = btn.dataset.view === viewName;
    btn.classList.toggle("is-active", act);
    if (act) btn.setAttribute("aria-current", "page");
    else btn.removeAttribute("aria-current");
  });

  if (viewName === "today") renderTodayView();
  if (viewName === "exercises") renderExercisesView();
  if (viewName === "timer") renderTimerView();
  if (viewName === "log") renderLogView();
  if (viewName === "safety") renderSafetyView();

  window.scrollTo({ top: 0, behavior: "instant" });
}

function openLightbox(exId) {
  const ex = EXERCISE_MAP[exId];
  if (!ex) return;
  document.getElementById("lightbox-title").textContent = `${ex.nameAr}`;
  document.getElementById("lightbox-sub").textContent = `تمرين ${toAr(ex.id)} من ١٩ · ${ex.nameEn}`;
  const img = document.getElementById("lightbox-img");
  img.src = plateSrc(ex.id);
  img.alt = `الرسم الأصلي: ${ex.nameAr}`;
  document.getElementById("lightbox-cue").textContent = ex.cue;
  document.getElementById("lightbox-modal").classList.remove("is-hidden");
}

function openExerciseModal(exId) {
  const ex = EXERCISE_MAP[exId];
  if (!ex) return;
  document.getElementById("ex-modal-kicker").textContent = `تمرين ${toAr(ex.id)} من ١٩ · ${ex.targetMuscles}`;
  document.getElementById("ex-modal-title").textContent = ex.nameAr;
  document.getElementById("ex-modal-body").innerHTML = renderExerciseCardHTML(ex, { inModal: true });
  document.getElementById("exercise-modal").classList.remove("is-hidden");
  window.__openModalExId = exId;
}

function closeModal(id) {
  const el = document.getElementById(id);
  if (el) el.classList.add("is-hidden");
  if (id === "exercise-modal") window.__openModalExId = null;
}

function refreshActiveViews() {
  renderTodayView();
  if (state.activeView === "exercises") renderExercisesView();
  if (state.activeView === "log") renderLogView();
  if (state.activeView === "safety") renderSafetyView();
  if (window.__openModalExId) {
    const ex = EXERCISE_MAP[window.__openModalExId];
    const body = document.getElementById("ex-modal-body");
    if (ex && body) body.innerHTML = renderExerciseCardHTML(ex, { inModal: true });
  }
}

function renderAll() {
  switchView(state.activeView || "today");
}


/* ---------- Animated illustrations ---------- */
const prefersReducedMotion = () =>
  window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

function animToggleInner() {
  const reduced = prefersReducedMotion();
  return `<span class="anim-ico" aria-hidden="true">${reduced ? "▶" : "❚❚"}</span><span class="anim-lbl">${reduced ? "تشغيل الحركة" : "إيقاف الحركة"}</span>`;
}

function syncAnimToggle(media, btn) {
  const on = media.dataset.anim === "on";
  if (btn) {
    btn.setAttribute("aria-pressed", on ? "true" : "false");
    btn.setAttribute("aria-label", on ? "إيقاف حركة الرسم" : "تشغيل حركة الرسم");
    const ico = btn.querySelector(".anim-ico");
    const lbl = btn.querySelector(".anim-lbl");
    if (ico) ico.textContent = on ? "❚❚" : "▶";
    if (lbl) lbl.textContent = on ? "إيقاف الحركة" : "تشغيل الحركة";
  }
}

/* ---------- Global Event Delegation ---------- */
document.addEventListener("click", (e) => {
  const closeEl = e.target.closest("[data-close-modal]");
  if (closeEl) {
    closeModal(closeEl.dataset.closeModal);
    return;
  }

  const navBtn = e.target.closest(".nav-btn");
  if (navBtn) {
    switchView(navBtn.dataset.view);
    return;
  }

  const actEl = e.target.closest("[data-action]");
  if (!actEl) return;
  const action = actEl.dataset.action;

  switch (action) {
    case "goto-view":
      switchView(actEl.dataset.view);
      break;

    case "set-week":
      state.activeWeek = Number(actEl.dataset.week);
      saveState();
      if (state.activeView === "today") renderTodayView();
      else renderLogView();
      break;

    case "set-day":
      state.activeDay = actEl.dataset.day;
      saveState();
      renderTodayView();
      break;

    case "today-filter":
      state.todayFilter = actEl.dataset.val;
      saveState();
      renderTodayView();
      break;

    case "mark-day-done": {
      const sch = WEEKLY_SCHEDULE.find((d) => d.key === state.activeDay);
      if (!sch) break;
      const comp = getDayCompletion(state.activeWeek, state.activeDay);
      const nextDone = comp.done !== comp.total;
      sch.exerciseIds.forEach((id) => {
        const ex = EXERCISE_MAP[id];
        setEntry(state.activeWeek, state.activeDay, id, {
          done: nextDone,
          sets: Array(ex.sets).fill(nextDone),
        });
      });
      showToast(nextDone ? "تم تسجيل إنجاز جميع تمارين اليوم!" : "تم إلغاء تحديد اليوم");
      refreshActiveViews();
      break;
    }

    case "toggle-set": {
      const exId = Number(actEl.dataset.exId);
      const idx = Number(actEl.dataset.setIdx);
      const entry = getEntry(state.activeWeek, state.activeDay, exId);
      const sets = [...entry.sets];
      sets[idx] = !sets[idx];
      const allDone = sets.every(Boolean);
      setEntry(state.activeWeek, state.activeDay, exId, { sets, done: allDone ? true : entry.done });
      refreshActiveViews();
      break;
    }

    case "toggle-done": {
      const exId = Number(actEl.dataset.exId);
      const ex = EXERCISE_MAP[exId];
      const entry = getEntry(state.activeWeek, state.activeDay, exId);
      const nextDone = !entry.done;
      setEntry(state.activeWeek, state.activeDay, exId, {
        done: nextDone,
        sets: nextDone ? Array(ex.sets).fill(true) : entry.sets,
      });
      showToast(nextDone ? `أحسنت — تم إنجاز ${ex.nameAr}` : "تم إلغاء علامة الإنجاز");
      refreshActiveViews();
      break;
    }

    case "set-ex-filter":
      state.exerciseFilter = actEl.dataset.filter;
      saveState();
      renderExercisesView();
      break;

    case "zoom-image":
      openLightbox(Number(actEl.dataset.exId));
      break;

    case "toggle-anim": {
      const media = actEl.closest(".ex-media-wrap")?.querySelector(".ex-media");
      if (!media) break;
      media.dataset.anim = media.dataset.anim === "on" ? "off" : "on";
      syncAnimToggle(media, actEl);
      break;
    }

    case "open-exercise":
      openExerciseModal(Number(actEl.dataset.exId));
      break;

    case "launch-timer": {
      const mode = actEl.dataset.mode || "hold";
      const seconds = Number(actEl.dataset.seconds) || 20;
      const label = actEl.dataset.label || "";
      stopTimerInterval();
      state.timer.mode = mode;
      state.timer.duration = seconds;
      timerRuntime.customLabel = label;
      timerRuntime.total = seconds;
      timerRuntime.remaining = seconds;
      timerRuntime.inPrep = false;
      timerRuntime.breathTotalElapsed = 0;
      timerRuntime.breathPhase = "inhale";
      timerRuntime.breathPhaseSec = 4;
      closeModal("exercise-modal");
      switchView("timer");
      break;
    }

    case "timer-mode": {
      const nextMode = actEl.dataset.mode;
      stopTimerInterval();
      state.timer.mode = nextMode;
      timerRuntime.customLabel = "";
      const defaultDur = nextMode === "breathing" ? 120 : nextMode === "rest" ? 60 : 20;
      resetTimer(defaultDur);
      renderTimerView();
      break;
    }

    case "timer-preset":
      timerRuntime.customLabel = "";
      resetTimer(Number(actEl.dataset.seconds));
      renderTimerView();
      break;

    case "timer-adjust": {
      const delta = Number(actEl.dataset.delta);
      const next = Math.max(5, Math.min(600, timerRuntime.total + delta));
      resetTimer(next);
      renderTimerView();
      break;
    }

    case "timer-toggle":
      if (timerRuntime.running) {
        stopTimerInterval();
        updateTimerUI();
      } else {
        startTimer();
      }
      break;

    case "timer-reset":
      resetTimer(timerRuntime.total);
      break;

    case "timer-toggle-prep":
      state.timer.prepEnabled = !state.timer.prepEnabled;
      saveState();
      renderTimerView();
      break;

    case "timer-toggle-sound":
      state.timer.soundEnabled = !state.timer.soundEnabled;
      saveState();
      renderTimerView();
      break;

    case "set-log-tab":
      state.logTab = actEl.dataset.tab;
      saveState();
      renderLogView();
      break;

    case "toggle-daily-cell": {
      const w = Number(actEl.dataset.week);
      const exId = Number(actEl.dataset.exId);
      const dk = actEl.dataset.day;
      if (!state.dailyGrid[w]) state.dailyGrid[w] = {};
      if (!state.dailyGrid[w][exId]) state.dailyGrid[w][exId] = {};
      const next = !state.dailyGrid[w][exId][dk];
      state.dailyGrid[w][exId][dk] = next;
      // Mirror onto progress for consistency
      if (!state.progress[w]) state.progress[w] = {};
      if (!state.progress[w][dk]) state.progress[w][dk] = {};
      const prev = getEntry(w, dk, exId);
      state.progress[w][dk][exId] = { ...prev, done: next };
      saveState();
      renderLogView();
      break;
    }

    case "delete-note": {
      const id = actEl.dataset.id;
      state.clinicianNotes = state.clinicianNotes.filter((n) => n.id !== id);
      saveState();
      renderLogView();
      break;
    }

    case "export-data": {
      const blob = new Blob([JSON.stringify(state, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `pelvic-neck-progress-${new Date().toISOString().slice(0, 10)}.json`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
      showToast("تم تصدير نسخة من سجلك");
      break;
    }

    case "print-page":
      window.print();
      break;

    case "reset-data":
      if (confirm("هل أنت متأكد من مسح جميع البيانات والتقدم المحفوظ على هذا الجهاز؟")) {
        localStorage.removeItem(STORAGE_KEY);
        state = defaultState();
        showToast("تمت إعادة تعيين السجل");
        renderAll();
      }
      break;

    case "install-pwa":
      triggerInstall();
      break;
  }
});

// Input persistence (sets/reps/weight, strength log, pain log, baseline measurements)
document.addEventListener("input", (e) => {
  const el = e.target;
  const action = el.dataset?.action;
  if (!action) return;

  if (action === "input-entry") {
    const exId = Number(el.dataset.exId);
    const field = el.dataset.field;
    setEntry(state.activeWeek, state.activeDay, exId, { [field]: el.value });
  } else if (action === "strength-input") {
    const exId = Number(el.dataset.exId);
    const w = Number(el.dataset.week);
    if (!state.strengthLog[exId]) state.strengthLog[exId] = {};
    state.strengthLog[exId][w] = el.value;
    saveState();
  } else if (action === "pain-input") {
    const area = el.dataset.area;
    const w = Number(el.dataset.week);
    const v = el.value === "" ? "" : Math.max(0, Math.min(10, Number(el.value)));
    if (!state.painLog[area]) state.painLog[area] = {};
    state.painLog[area][w] = v;
    saveState();
  } else if (action === "baseline-input") {
    const metric = el.dataset.metric;
    const col = el.dataset.col;
    if (!state.baseline[metric]) state.baseline[metric] = {};
    state.baseline[metric][col] = el.value;
    saveState();
  }
});

// Re-check pain warning after leaving pain cell
document.addEventListener("change", (e) => {
  if (e.target?.dataset?.action === "pain-input" && state.activeView === "log") {
    renderLogView();
  }
});

// Keyboard Escape closes modals
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") {
    closeModal("lightbox-modal");
    closeModal("exercise-modal");
  }
});

/* ---------- PWA Install Prompt & Offline Status ---------- */
async function triggerInstall() {
  if (!deferredInstallPrompt) return;
  deferredInstallPrompt.prompt();
  const res = await deferredInstallPrompt.userChoice;
  if (res.outcome === "accepted") {
    showToast("تم تثبيت التطبيق على جهازك");
  }
  deferredInstallPrompt = null;
  document.getElementById("btn-install-header")?.classList.add("is-hidden");
  if (state.activeView === "safety") renderSafetyView();
}

window.addEventListener("beforeinstallprompt", (e) => {
  e.preventDefault();
  deferredInstallPrompt = e;
  document.getElementById("btn-install-header")?.classList.remove("is-hidden");
  if (state.activeView === "safety") renderSafetyView();
});

document.getElementById("btn-install-header")?.addEventListener("click", triggerInstall);

function updateOnlineStatus() {
  const pill = document.getElementById("offline-pill");
  if (pill) pill.classList.toggle("is-hidden", navigator.onLine);
}
window.addEventListener("online", updateOnlineStatus);
window.addEventListener("offline", updateOnlineStatus);
updateOnlineStatus();

// Service Worker registration
if ("serviceWorker" in navigator) {
  window.addEventListener("load", () => {
    navigator.serviceWorker
      .register("./sw.js")
      .then((reg) => {
        reg.addEventListener("updatefound", () => {
          const nw = reg.installing;
          if (!nw) return;
          nw.addEventListener("statechange", () => {
            if (nw.state === "installed" && navigator.serviceWorker.controller) {
              showToast("يتوفر تحديث جديد — أعد فتح التطبيق");
            }
          });
        });
      })
      .catch(() => {});
  });
}

// Re-initialize timer defaults cleanly and render initial view
timerRuntime.total = state.timer.duration || 20;
timerRuntime.remaining = state.timer.duration || 20;
renderAll();
