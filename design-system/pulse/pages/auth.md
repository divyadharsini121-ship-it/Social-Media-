# Page Spec: Authentication (`auth.md`)

> **Extends:** `design-system/pulse/MASTER.md`
> **Covers:** Login (`/login/`) and Register (`/register/`) views.
> **Purpose:** Fast, accessible, reassuring authentication with glass-framed `#FCFFFF` cards over the `#EE5001` canvas.

---

## 1. Layout & Visual Architecture

- **Canvas:** Full-height `#EE5001` background with subtle diagonal `.pulse-streak` Acid Lime motion-blur accents (`aria-hidden="true"`, disabled under `prefers-reduced-motion: reduce`).
- **Centered Column:** `max-width: 480px; margin: 0 auto;` centered vertically with generous top clearance below the floating pill navbar (`padding-top: 104px`, `padding-bottom: 64px`, `16px` horizontal padding on `375px` mobile).
- **Header Wordmark:** Compact `PULSE` display mark (`Space Grotesk`, `700`, `clamp(2.5rem, 6vw, 3.5rem)`, `#FCFFFF`) above the card, paired with a high-contrast `#111111`-ink pill subtitle inside a `rgba(252, 255, 255, 0.88)` chip.
- **Glass-Framed Solid Card:**
  - Outer glass frame: `background: rgba(252, 255, 255, 0.24); backdrop-filter: blur(14px); border: 1px solid rgba(252, 255, 255, 0.45); border-radius: 32px; padding: 10px;`
  - Inner solid card: `background: #FCFFFF; border-radius: 24px; padding: 32px;` (`22px` on `375px` mobile).

---

## 2. Mode Switcher & Form Anatomy

### Mode Pill Tabs (Top of Inner Card)
- Segmented pill container (`background: #F4F4F5; border-radius: 9999px; padding: 4px; display: grid; grid-template-columns: 1fr 1fr; gap: 4px;`).
- Active route (`Log in` or `Sign up`) uses `#C8FD03` background + `#111111` bold ink; inactive tab uses transparent background + `#111111` ink with hover `#E4E4E7`.

### Explicit Form Labels & Inputs (Mandatory)
- Every input has a visible `<label for="id_...">` stacked above it (`#111111`, `font-weight: 600`, `0.875rem`). Never placeholder-only.
- **Login Form Fields:**
  - `Username` (`<input type="text" autocomplete="username" required>`)
  - `Password` (`<input type="password" autocomplete="current-password" required>`) with optional inline SVG eye/eye-off toggle (`type="button"`, `aria-label="Show password"`, `aria-pressed`).
- **Register Form Fields:**
  - `Username` (`<input type="text" autocomplete="username" required>`) + helper text (`#52525B`, linked via `aria-describedby`).
  - `Email` (if present in form, `<input type="email" autocomplete="email">`).
  - `Password` (`<input type="password" autocomplete="new-password" required>`) + password rules helper (`#52525B`).
  - `Confirm password` (`<input type="password" autocomplete="new-password" required>`).

### Submit & Secondary Links
- Full-width primary CTA: `.btn-lime` (`border-radius: 9999px; min-height: 48px; width: 100%;`): `"Log in to Pulse"` or `"Create Account"`.
- Cross-link footer inside white card: `"New here?"` -> `"Create an account"` (or `"Already have an account?"` -> `"Log in"`) in `#B83A00` (`5.73:1` contrast on `#FCFFFF`) with `underline` on hover.

---

## 3. States Matrix (Loading, Empty, Error)

| State | Trigger | UI Representation |
|-------|---------|-------------------|
| **Loading (Submitting)** | User submits Login or Register form | Submit button shows inline 16x16 SVG spinner + `"Signing in..."` / `"Creating account..."`, `disabled`, `aria-busy="true"` to prevent double-submit |
| **Non-Field Error** | Invalid credentials or expired CSRF/session | Top-of-form `#FEF2F2` banner (`border: 1.5px solid #DC2626`, `border-radius: 16px`, `role="alert"`) with SVG alert-circle icon and clear copy |
| **Field Validation Error** | Username taken, password mismatch, weak password, empty required field | Input switches to `border-color: #DC2626; background: #FEF2F2;`, paired with `<p class="field-error" role="alert">` in `#DC2626` directly beneath the input and linked via `aria-describedby` |
| **Post-Auth Empty / First-Run** | Newly registered user lands on Home | Redirects to `home` or `profile` where calm empty-state onboarding guides their first post or creator follow |
