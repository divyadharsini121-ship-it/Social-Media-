# Pulse — Design System Master Specification

> **HIERARCHY RULE:** When building a specific page, check `design-system/pulse/pages/[page-name].md` first.
> Page files extend and override this Master file for page-specific layout, states, and component wiring.
> All global tokens, contrast rules, motion rules, and accessibility standards below apply everywhere.

---

**Project:** Pulse (Social Media Web App)
**Stack:** Django Templates + Vanilla CSS + Progressive Enhancement JS (Fetch API for no-reload interactions)
**Visual Direction:** Kinetic Tangerine Editorial — bold `#EE5001` canvas, crisp `#FCFFFF` calm reading cards, electric `#C8FD03` Acid Lime action pills & kinetic streaks, high-legibility `#111111` ink.

---

## 1. Color System & Verified Contrast Rules

### Core Brand & Surface Tokens

| Token | Hex / Value | Role & Allowed Usage |
|-------|-------------|----------------------|
| `--color-brand-orange` | `#EE5001` | Main page canvas background, brand accent borders, large editorial graphics |
| `--color-surface-white` | `#FCFFFF` | Calm solid feed/form/profile cards; large hero wordmark & `>= 24px` display headings on orange |
| `--color-accent-lime` | `#C8FD03` | Primary CTA pill buttons, active nav pills, active badges/status dots, kinetic motion-blur streaks |
| `--color-accent-lime-hover` | `#D8FF45` | Hover state for Acid Lime buttons |
| `--color-ink` | `#111111` | Primary body/heading text on `#FCFFFF` cards, text on `#C8FD03` buttons, body text directly on `#EE5001` |
| `--color-ink-muted` | `#52525B` | Secondary text (timestamps, `@handles`, helper captions, counts) on `#FCFFFF` |
| `--color-link-accent` | `#B83A00` | Accessible burnt-tangerine text links on `#FCFFFF` surfaces |
| `--color-border-subtle` | `rgba(17, 17, 17, 0.10)` | Card borders, dividers, and input borders on `#FCFFFF` |
| `--color-border-strong` | `#111111` | High-contrast borders for secondary outline pills and focused inputs |
| `--color-glass-bg` | `rgba(252, 255, 255, 0.88)` | Frosted glass pill navbar, floating toolbars, glass hero chips (with `backdrop-filter: blur(16px)`) |
| `--color-glass-frame` | `rgba(252, 255, 255, 0.24)` | Outer decorative glass halo framing solid `#FCFFFF` cards (never place text directly on 24% opacity) |
| `--color-glass-border` | `rgba(252, 255, 255, 0.55)` | Crisp 1px specular rim on frosted glass containers |
| `--color-danger` | `#DC2626` | Error text, delete/destructive actions on `#FCFFFF` |
| `--color-danger-bg` | `#FEF2F2` | Inline error alert banner background |
| `--color-success` | `#15803D` | Success confirmation text on `#FCFFFF` |
| `--color-success-bg` | `#F0FDF4` | Success feedback banner background |

### WCAG 2.1 Contrast Guardrails (Verified)

1. **`#111111` on `#FCFFFF` — 18.78:1 (AAA):** Standard for all card headings, post body text, form labels, and inputs.
2. **`#111111` on `#C8FD03` — 15.74:1 (AAA):** Mandatory foreground for all Acid Lime buttons and active pills. Never put `#FCFFFF` text on `#C8FD03`.
3. **`#52525B` on `#FCFFFF` — 7.69:1 (AAA):** Safe for muted metadata (`@handle`, relative time, character counts). Never use lighter grays (`#94A3B8` / `#A1A1AA`) for readable text.
4. **`#FCFFFF` on `#EE5001` — 3.61:1 (AA Large Text ONLY):** Use `#FCFFFF` on `#EE5001` **only** for the huge `PULSE` hero wordmark and large headings (`>= 24px` or bold `>= 19px`). **Never** place small body copy, small nav links, or form captions directly on `#EE5001` in white.
5. **`#111111` on `#EE5001` — 5.20:1 (AA):** Use `#111111` (or place content inside a `#FCFFFF` / `--color-glass-bg` pill) for any small text sitting over the orange canvas.
6. **`#B83A00` on `#FCFFFF` — 5.73:1 (AA):** Use this darker tangerine shade instead of `#EE5001` for small clickable text links on white cards.
7. **`#DC2626` on `#FCFFFF` — 4.80:1 (AA) & `#15803D` on `#FCFFFF` — 4.99:1 (AA):** Accessible semantic feedback colors.

---

## 2. Typography

- **Heading & Display Font:** `Space Grotesk` (weights `500`, `600`, `700`) — geometric punch for the `PULSE` hero wordmark, section headers, usernames, and pill CTAs.
- **Body & UI Font:** `DM Sans` (weights `400`, `500`, `600`, `700`) — clean, calm legibility for posts, comments, labels, and long-form bios.

### Font Import & CSS Variables

```css
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,400;0,9..40,500;0,9..40,600;0,9..40,700;1,9..40,400&family=Space+Grotesk:wght@500;600;700&display=swap');

:root {
  --font-heading: 'Space Grotesk', system-ui, -apple-system, sans-serif;
  --font-body: 'DM Sans', system-ui, -apple-system, sans-serif;
}
```

### Type Scale

| Role | Font | Size (Desktop / Mobile) | Weight | Line Height | Tracking |
|------|------|--------------------------|--------|-------------|----------|
| Hero Wordmark (`PULSE`) | Space Grotesk | `clamp(4.25rem, 13vw, 9.5rem)` | `700` | `0.88` | `-0.04em` |
| Page Title (`h1`) | Space Grotesk | `2rem` (32px) / `1.625rem` (26px) | `700` | `1.15` | `-0.025em` |
| Section Title (`h2`) | Space Grotesk | `1.375rem` (22px) / `1.25rem` (20px) | `700` | `1.25` | `-0.015em` |
| Card / Author Title (`h3`) | Space Grotesk | `1.0625rem` (17px) | `600` | `1.3` | `-0.01em` |
| Post Body Copy | DM Sans | `1rem` (16px) | `400` | `1.6` | `0` |
| UI Control / Pill Label | Space Grotesk | `0.9375rem` (15px) | `600` | `1.2` | `0` |
| Metadata / Handle / Timestamp | DM Sans | `0.875rem` (14px) | `500` | `1.4` | `0` |
| Helper / Validation / Badge | DM Sans | `0.8125rem` (13px) | `500` | `1.4` | `0.01em` |

---

## 3. Layout Grid, Spacing & Breakpoints

### Spacing Scale
`--space-1: 4px`, `--space-2: 8px`, `--space-3: 12px`, `--space-4: 16px`, `--space-5: 20px`, `--space-6: 24px`, `--space-8: 32px`, `--space-12: 48px`, `--space-16: 64px`.

### Responsive Breakpoints & Container Rules

| Breakpoint | Width | Layout Behavior |
|------------|-------|-----------------|
| Mobile | `375px` (`< 640px`) | Single column, `16px` outer horizontal padding, floating nav collapses into compact top bar + accessible menu/links without wrapping overflow, full-width pill CTAs where appropriate |
| Tablet | `768px` (`>= 768px`) | `24px` outer horizontal padding, 2-column grids for creator/search cards, comfortable reading width |
| Laptop | `1024px` (`>= 1024px`) | Standard `max-width: 1152px` (`max-w-6xl`) container; 2-column feed + sticky sidebar (`minmax(0, 1fr) 340px`, `24px` gap) on Home/Explore |
| Desktop | `1440px` (`>= 1280px`) | `max-width: 1152px` centered with generous `#EE5001` Tangerine breathing room and kinetic lime streaks along edges |

- **Zero Horizontal Overflow:** `html, body { overflow-x: clip; }`; all media/cards use `min-width: 0; max-width: 100%;`.
- **Navbar Clearance:** Floating pill navbar sits at `top: 16px; left: 16px; right: 16px;` (`z-index: 50`). `<main>` always has `padding-top: 96px` (`88px` on `< 768px`) and `padding-bottom: 64px` so content is never obscured behind fixed chrome.

---

## 4. Visual Signature: Kinetic Streaks, Glass Chrome & Calm Cards

### A. Kinetic Acid Lime Motion-Blur Streaks
Decorative CSS gradient layers placed inside the hero and upper page backdrop (`position: absolute; inset: 0; overflow: hidden; pointer-events: none; z-index: 0;`) with `aria-hidden="true"`.

```css
.pulse-streak {
  position: absolute;
  border-radius: 9999px;
  background: linear-gradient(90deg, rgba(200, 253, 3, 0) 0%, rgba(200, 253, 3, 0.72) 48%, rgba(200, 253, 3, 0) 100%);
  filter: blur(26px);
  transform: rotate(-11deg);
  pointer-events: none;
  will-change: transform, opacity;
  animation: pulse-streak-drift 9s ease-in-out infinite alternate;
}

@keyframes pulse-streak-drift {
  0% { transform: rotate(-11deg) translateX(-18px); opacity: 0.75; }
  100% { transform: rotate(-11deg) translateX(18px); opacity: 0.95; }
}

@media (prefers-reduced-motion: reduce) {
  .pulse-streak {
    animation: none;
    transform: rotate(-11deg);
  }
}
```

### B. Floating Pill Glass Navbar
- Centered inside `max-width: 1152px`, `margin: 0 auto`, `border-radius: 9999px`, `padding: 10px 14px 10px 20px`.
- Surface: `background: rgba(252, 255, 255, 0.88); backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px); border: 1px solid rgba(252, 255, 255, 0.65); box-shadow: 0 10px 30px rgba(17, 17, 17, 0.12);`
- Brand mark: Inline SVG Pulse spark + `PULSE` in `Space Grotesk` bold `#111111`.
- Nav links (`Home`, `Explore`, `Search`, plus `Profile` / `Log in` / `Join`): Pill links (`border-radius: 9999px`, `min-height: 40px`, `padding: 8px 16px`), active route uses `background: #C8FD03; color: #111111; font-weight: 700;`.
- Mobile (`< 768px`): Brand mark + primary quick links or clean accessible menu toggle (`aria-expanded`, `aria-controls`) opening a glass pill dropdown panel (`border-radius: 24px`) directly beneath the bar—zero horizontal cramping.

### C. Glass-Framed Accent Wrapper vs Calm Solid Feed Cards
- **Glass Frame (Hero accent chips / Auth outer frame):** `background: rgba(252, 255, 255, 0.24); backdrop-filter: blur(14px); border: 1px solid rgba(252, 255, 255, 0.45); border-radius: 32px; padding: 10px;` wrapping a solid `#FCFFFF` inner card (`border-radius: 24px`).
- **Calm Feed / Content Card (`.pulse-card`):**
  - `background: #FCFFFF;`
  - `color: #111111;`
  - `border-radius: 24px;`
  - `border: 1px solid rgba(17, 17, 17, 0.08);`
  - `box-shadow: 0 10px 28px rgba(17, 17, 17, 0.10);`
  - `padding: 24px;` (`18px` on `375px` mobile)
  - Hover (interactive cards only): `transition: box-shadow 200ms ease, border-color 200ms ease;` -> `box-shadow: 0 14px 36px rgba(17, 17, 17, 0.14); border-color: rgba(17, 17, 17, 0.18);`. **NO `transform: scale(...)`** on cards.

---

## 5. Core Component Specs

### Buttons (All Pill-Shaped: `border-radius: 9999px`)

```css
.btn-pill {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  min-height: 44px;
  padding: 10px 22px;
  border-radius: 9999px;
  font-family: var(--font-heading);
  font-size: 0.9375rem;
  font-weight: 600;
  line-height: 1;
  cursor: pointer;
  text-decoration: none;
  border: 1.5px solid transparent;
  transition: background-color 180ms ease, border-color 180ms ease, color 180ms ease, box-shadow 180ms ease;
}

.btn-lime {
  background: #C8FD03;
  color: #111111;
  box-shadow: 0 4px 14px rgba(17, 17, 17, 0.12);
}
.btn-lime:hover {
  background: #D8FF45;
  box-shadow: 0 6px 18px rgba(17, 17, 17, 0.18);
}

.btn-dark {
  background: #111111;
  color: #FCFFFF;
}
.btn-dark:hover {
  background: #27272A;
}

.btn-outline {
  background: #FCFFFF;
  color: #111111;
  border-color: rgba(17, 17, 17, 0.22);
}
.btn-outline:hover {
  background: #F4F4F5;
  border-color: #111111;
}

.btn-danger-outline {
  background: #FEF2F2;
  color: #DC2626;
  border-color: #FECACA;
}
.btn-danger-outline:hover {
  background: #FEE2E2;
  border-color: #DC2626;
}
```

### Interactive Action Pills (Like & Follow — No-Reload)
- **Like Pill:** `aria-pressed="true|false"`, Heart SVG (`20x20`, outline when unliked, solid `#EE5001` or `#111111` on `#C8FD03` active tint when liked) + numeric count (`tabular-nums`).
  - Default: `#F4F4F5` bg, `#111111` text/icon.
  - Liked (`is-liked`): `#C8FD03` bg, `#111111` bold text + filled heart icon.
- **Follow / Following Pill:** `aria-pressed="true|false"`, `min-width: 108px`, `min-height: 40px`.
  - Not following: `.btn-lime` (`Follow` + plus icon).
  - Following (`is-following`): `.btn-outline` (`Following` + check icon; hover label or accessible title indicates unfollow).
- **Optimistic + Error Recovery:** Disable duplicate clicks while in flight (`aria-busy="true"`), update UI smoothly (`180ms`), revert state and announce failure in an inline `role="alert"` region if the fetch request fails.

### Form Inputs & Labels
- **Explicit `<label>` Required:** Every `<input>`, `<textarea>`, and `<select>` MUST have a visible `<label for="id_...">` stacked above the field (`font-weight: 600; font-size: 0.875rem; color: #111111; margin-bottom: 6px;`). Never rely on `placeholder` alone.
- **Field Styling:** `background: #FCFFFF; color: #111111; border: 1.5px solid rgba(17, 17, 17, 0.18); border-radius: 16px; padding: 12px 16px; min-height: 46px; font-size: 1rem; width: 100%;`
- **Focus State:** `border-color: #111111; outline: 3px solid #C8FD03; outline-offset: 1px;`
- **Error State:** `border-color: #DC2626; background: #FEF2F2;` paired with `<p class="field-error" role="alert">` directly below the input.

### Badges & Chips
- Pill badges (`border-radius: 9999px; padding: 4px 12px; font-size: 0.8125rem; font-weight: 600;`):
  - Active/Featured: `#C8FD03` bg + `#111111` text.
  - Neutral: `#F4F4F5` bg + `#111111` text.

### Avatars & Post Images
- **Avatars:** Circular (`border-radius: 9999px; object-fit: cover; border: 2px solid #FCFFFF; box-shadow: 0 2px 8px rgba(17,17,17,0.12);`). When a user has no uploaded avatar, render a crisp monogram circle (`#111111` bg + `#C8FD03` initials) with descriptive `alt` or `aria-hidden="true"` when adjacent to the user's name.
- **Post Media:** `border-radius: 16px; width: 100%; max-height: 460px; object-fit: cover; border: 1px solid rgba(17, 17, 17, 0.08);`. Always include meaningful `alt` text.

---

## 6. Iconography, Focus, Motion & Quality Checklist

### Icon Rules (Zero Emojis as UI Icons)
- Use **inline SVG icons** (`viewBox="0 0 24 24"`, `width="20" height="20"`, `stroke-width="2"`, `stroke-linecap="round"`, `stroke-linejoin="round"`) in consistent Heroicons/Lucide style.
- **Never** use emojis (`🔥`, `❤️`, `🔍`, `👤`, `➕`, `⚙️`, `✨`) as UI icons in nav links, buttons, stats, or empty states.
- Decorative icons inside labeled buttons carry `aria-hidden="true"`. Icon-only buttons (e.g., mobile menu toggle, delete, clear search) MUST have `aria-label`.

### Keyboard Focus & Motion
- `:focus-visible`: Never `outline: none` without replacement.
  - On `#FCFFFF` or `#C8FD03`: `outline: 3px solid #111111; outline-offset: 2px;`.
  - On `#EE5001` or `#111111`: `outline: 3px solid #C8FD03; outline-offset: 2px;`.
- Transitions: `150ms–250ms` only (`background-color`, `border-color`, `color`, `box-shadow`, `opacity`).
- Reduced motion: `@media (prefers-reduced-motion: reduce)` disables `.pulse-streak` animation and sets transition durations to `0.01ms` (while preserving loading spinners only if explicitly needed, or static text indicator).

### Mandatory Async / Page States (Every Page)
1. **Loading State:** Inline spinner SVG (`animate-spin` only while active) or `#F4F4F5` skeleton placeholder inside `#FCFFFF` card + `aria-busy="true"`.
2. **Empty State:** Calm `#FCFFFF` card with centered 40x40 outline SVG icon in a `#C8FD03` pill badge, concise title, 1-sentence guidance, and primary Acid Lime pill CTA.
3. **Error State:** High-contrast `#FEF2F2` banner (`border: 1.5px solid #DC2626`, `#DC2626` alert icon + `#111111` or `#DC2626` text, `role="alert"`) and retry/dismiss control.

### Pre-Delivery Verification Checklist
- [ ] Tested cleanly at `375px`, `768px`, `1024px`, and `1440px` with zero horizontal scroll
- [ ] All interactive elements (`a`, `button`, clickable cards) have `cursor: pointer` and `>= 44px` touch target
- [ ] Text contrast `>= 4.5:1` everywhere (`#FCFFFF` on `#EE5001` restricted strictly to large `>= 24px` headings/hero)
- [ ] Visible `:focus-visible` ring on every control; skip-to-content link at top of `base.html`
- [ ] Every form input has an explicit `<label for="...">`
- [ ] Zero emoji icons; uniform 24x24 viewBox SVG icons throughout
- [ ] `prefers-reduced-motion: reduce` disables streak drift and smooth transitions
- [ ] Loading, empty, and error states implemented for all feeds, forms, and fetch toggles
