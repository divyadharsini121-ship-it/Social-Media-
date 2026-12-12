# Page Spec: Search People (`search.md`)

> **Extends:** `design-system/pulse/MASTER.md`
> **Covers:** User Search (`/search/`).
> **Purpose:** Fast username & bio search with scannable creator cards and zero-reload follow toggles.

---

## 1. Layout & Visual Architecture

- **Focused Container:** `max-width: 840px; margin: 0 auto;` (`padding-top: 96px` desktop, `88px` mobile; `16px` mobile horizontal padding).
- **Editorial Header:** Large `Space Grotesk` title (`"Find Creators"`, `clamp(2rem, 4.5vw, 3rem)`, `#FCFFFF` over `#EE5001` canvas) with subtle `.pulse-streak` Acid Lime glow behind (`aria-hidden="true"`).

---

## 2. Search Bar Card

- **Surface:** Glass-framed solid `#FCFFFF` card (`border-radius: 24px; padding: 20px;`).
- **Explicit Form Labeling:**
  - Visible `<label for="id_q">Search by username or bio</label>` (`#111111`, `font-weight: 600`, `margin-bottom: 8px`).
- **Search Input Group:**
  - Responsive flex row (`flex-direction: column` on `375px` mobile if needed, or input + pill button side-by-side wrapping cleanly; zero horizontal overflow).
  - Input container with leading 20x20 magnifying glass SVG (`#52525B`, `aria-hidden="true"`), `<input id="id_q" name="q" type="search" value="{{ query }}">`, optional `"Clear"` icon button (`aria-label="Clear search"`), and `.btn-lime` `"Search"` pill submit (`min-height: 46px`).

---

## 3. Results Grid & User Cards

- **Result Summary Bar:** Frosted-glass pill (`rgba(252, 255, 255, 0.88)`, `#111111` ink) displaying `"Showing N creators for '<query>'"` (escaped safely via Django template auto-escaping).
- **Grid:**
  - `375px`: 1 column (`gap: 14px`).
  - `768px+`: 2 columns (`grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 18px;`) or clean full-width horizontal cards.
- **User Card (`.pulse-card` `#FCFFFF`, `padding: 20px`):**
  - Left: `52px` circular avatar (or `#111111` + `#C8FD03` monogram fallback) + username link (`Space Grotesk` `600`, `#111111`) + `@handle` (`#52525B`).
  - Middle: 1–2 line bio preview (`DM Sans`, `#111111`, clamped cleanly) + `"N followers · M posts"` (`#52525B`, `tabular-nums`, `data-followers-count`).
  - Right / Footer Action:
    - **Other User (Authenticated):** **No-reload Follow / Following pill** (`aria-pressed="true|false"`, `data-follow-url`, `.btn-lime` `"Follow"` <-> `.btn-outline` `"Following"`). Updates button and follower count in place.
    - **Current User:** Neutral `#F4F4F5` pill (`"You"`) + `"View Profile"` link.
    - **Anonymous Visitor:** `.btn-outline` `"View Profile"` pill.

---

## 4. States Matrix (Loading, Empty, Error)

| State | Trigger | UI Representation |
|-------|---------|-------------------|
| **Loading (Search / Follow)** | Form submit or clicking Follow pill | Button shows `disabled` + `aria-busy="true"` + 16x16 SVG spinner |
| **Initial / Empty Query** | `/search/` loaded without `?q=` (or suggested browse) | Calm `#FCFFFF` card with 40x40 SVG users icon inside `#C8FD03` circle, `"Search the Pulse community"`, short helper tip, and `.btn-outline` `"Explore All Creators"` link |
| **No Results Found** | Non-empty `q` matches 0 users | Calm `#FCFFFF` card with SVG search-off icon in `#C8FD03` badge, `"No creators matched '<query>'"`, `"Try a shorter username or browse active creators on Explore."`, and `.btn-lime` `"Clear Search"` + `.btn-outline` `"Go to Explore"` |
| **Async Error** | No-reload Follow `fetch()` fails | Reverts button & follower count; shows `#FEF2F2` `role="alert"` banner at top of results (`"Could not update follow status. Please try again."`) |
