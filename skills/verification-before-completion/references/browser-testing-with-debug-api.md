# Browser Testing with Debug API

## Context

When testing interactive Vue.js SPAs (especially PrimarySchoolMathematics), use the app's built-in debug API (`window.__psm_debug`) for efficient automated testing. This avoids fragile DOM-based clicks.

## Available API

Standard shape (PrimarySchoolMathematics):
```js
window.__psm_debug.state()
// → { phase, isAssessment, groupIdx, answersCount, correctCount, totalQuestions, hasProfile }

window.__psm_debug.answer(isCorrect = true)
// → { ok: true, equation, answer, isCorrect }
// Answers current question. isCorrect=true uses solution, false uses solution+1.

window.__psm_debug.answerN(count, isCorrect)
// → { ok: true, done: count }
// Answers N questions sequentially. Returns after all done.
```

## Workflow for Testing a Full Cycle

### 1. Reset state
```js
localStorage.clear()
// Then navigate to /home to trigger fresh diagnostic
```

### 2. Run diagnostic
```js
// Answer first 3 questions correctly
await window.__psm_debug.answerN(3, true)
// Answer last 2 incorrectly (to create mixed profile)
await window.__psm_debug.answerN(2, false)
```

### 3. Check adaptive state
```js
window.__psm_debug.state()
// { phase: "practice", groupIdx: 1, totalQuestions: N }
```

### 4. Answer group questions
```js
// For groups with ≤6 questions, answerN usually works
await window.__psm_debug.answerN(6, true)
```

### 5. Handle self-evaluation dialog
After each group, a dialog opens. Click the middle face (already selected by default):
```js
// Click the middle face emoji to dismiss
// The ref comes from browser_snapshot output
```

### 6. Skip the rest (for verification pass only)
To fast-forward through the entire practice, use answerN repeatedly until `state()?.phase === 'idle'`.

## Pitfalls

- **answerN timeout**: For groups with many questions (≥10), answerN can timeout because of 800ms feedback delay per question. Break into chunks: `answerN(6, true)` then `answerN(4, true)` etc.
- **answerN skips dynamic swaps**: The debug API answers questions sequentially without re-reading the question before each answer. Per-question adjustments (like mastery check changing inputMode) won't be visible via answerN.
- **Dialog handling**: The self-evaluation dialog uses `SELECT_CONFIRM_DELAY_MS` (800ms) before emitting. Clicking the same face twice won't re-trigger — click a different face first.
- **Console errors**: After reload, check `browser_console()` for module import errors (common after code changes — Vite hot reload can miss broken imports).

## Diagnostic Issues

The diagnostic only saves 4 out of 5 answers due to timing (the `completeAssessment` trigger captures before the last answer is fully processed). When testing profile-driven features, use `abilityProfile.diagAnswers` for profile computation.
