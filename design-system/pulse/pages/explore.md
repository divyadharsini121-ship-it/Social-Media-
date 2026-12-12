# Page Spec: Explore (`explore.md`)

> **Extends:** `design-system/pulse/MASTER.md`
> **Purpose:** Public discovery hub showcasing all community posts alongside an interactive Active Creators strip.

---

## 1. Layout & Visual Architecture

### Top Navigation
- Global floating frosted-glass pill navbar (`MASTER.md §4B`), with `Explore` highlighted in `#C8FD03` Acid Lime pill.

### Editorial Page Header
- Sits over `#EE5001` canvas with subtle `.pulse-streak` Acid Lime glow (`aria-hidden="true"`, disabled under `prefers-reduced-motion: reduce`).
- **Title:** `Explore` (`Space Grotesk`, `700`, `clamp(2.25rem, 5vw, 3.5rem)`, `#FCFFFF` — large display size passes WCAG `>= 3:1` on `#EE5001`).
- **Frosted Pill Summary Bar:** `rgba(252, 255, 255, 0.88)` pill container (`#111111` ink) displaying live discovery counts (`N Posts · M Creators`) and a quick `"Find People"` pill link to `search`.

---

## 2. Page Sections

### A. Active Creators Strip
- **Container:** `max-width: 1152px`, `#FCFFFF` section header pill or clean white-card strip.
- **Responsive Layout:**
  - `375px` / `768px`: Horizontal card carousel inside a bounded container (`display: flex; gap: 16px; overflow-x: auto; scroll-snap-type: x mandatory; padding-bottom: 8px;`) so cards snap smoothly without causing document-level horizontal overflow.
  - `1024px` / `1440px`: Responsive 3–4 column grid (`grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap: 16px;`).
- **Creator Card (`.pulse-card`, compact `padding: 18px`):**
  - `48px` circular avatar + username (`Space Grotesk` `600`, `#111111`) + `@handle` (`#52525B`).
  - Short bio excerpt (1 line truncated with `text-overflow: ellipsis`, `#52525B`) + `"N followers · M posts"` metadata.
  - Action row:
    - Profile link (`.btn-outline`, `min-height: 40px`).
    - **No-Reload Follow Toggle Pill** (for authenticated users viewing other creators): `.btn-lime` (`"Follow"`) <-> `.btn-outline` (`"Following"`), `aria-pressed="true|false"`. For anonymous visitors, links to `login` with `?next=`.

### B. All Posts Discovery Grid
- **Responsive Layout:**
  - `375px` / `768px`: Single-column stack (`gap: 16px` / `20px`).
  - `1024px` / `1440px`: Balanced 2-column grid (`grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 24px; align-items: start;`).
- **Post Card (`.pulse-card`):**
  - Identical calm `#FCFFFF` anatomy as `home.md`: avatar, author link, timestamp, body copy, optional post image (`max-height: 360px` to keep grid rhythm even), and footer with **no-reload Like pill**, comment count pill, and `"Open"` detail link (`#B83A00`).
  - Hover transition (`box-shadow` & `border-color`, `200ms`, zero scale shift).

---

## 3. States Matrix (Loading, Empty, Error)

| State | Trigger | UI Representation |
|-------|---------|-------------------|
| **Loading (Async Toggle)** | Clicking Follow or Like pill | Button `aria-busy="true"`, disabled briefly with 16x16 SVG spinner; no full-page reload |
| **Empty Creators Strip** | No creators exist yet | Compact `#FCFFFF` notice card with SVG user-group icon + `"Creators will appear here as soon as people join Pulse."` |
| **Empty Posts Grid** | Zero posts published on the platform | Centered `#FCFFFF` `.pulse-card` with SVG compass icon in `#C8FD03` circle, `"No pulses discovered yet"`, short explanation, and `.btn-lime` `"Create the First Post"` CTA linking to `home` |
| **Error State** | Failed Follow/Like `fetch()` or server error | Inline `#FEF2F2` `role="alert"` banner with `#DC2626` alert icon, readable message, and retry/dismiss pill button |
