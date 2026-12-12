# Page Spec: Profile & Edit Profile (`profile.md`)

> **Extends:** `design-system/pulse/MASTER.md`
> **Covers:** Public/Own Profile (`/profile/<username>/`) and Edit Profile (`/profile/edit/` or inline edit drawer/card).
> **Purpose:** Showcase creator identity, live follower/following counts, safe avatar upload preview, and chronological user posts.

---

## 1. Layout & Visual Architecture

- **Container:** `max-width: 1024px; margin: 0 auto;` with `padding-top: 96px` (`88px` mobile) below the floating pill navbar.
- **Top Identity Card (`.pulse-card` `#FCFFFF`, `border-radius: 24px`):**
  - Framed cleanly against `#EE5001` canvas with subtle `.pulse-streak` behind the top edge (`aria-hidden="true"`).
  - **Responsive Header Row:**
    - `768px+`: Horizontal flex (`align-items: center; justify-content: space-between; gap: 24px;`).
    - `375px` mobile: Clean vertical stack (`gap: 16px`), zero horizontal overflow.
  - **Avatar:** `96px` (`72px` on mobile) circular avatar with `3px solid #C8FD03` outer ring. Monogram fallback (`#111111` bg + `#C8FD03` initials) when no image is uploaded.
  - **User Identity:**
    - Display / Username (`h1`, `Space Grotesk`, `700`, `1.875rem` / `1.5rem` mobile, `#111111`).
    - `@username` + `"Joined Month Year"` (`#52525B`, `0.875rem`).
    - Bio paragraph (`DM Sans`, `1rem`, `line-height: 1.6`, `#111111`, `max-width: 62ch`). Muted italic/secondary text (`#52525B`) when bio is blank (`"No bio added yet."`).
  - **Metrics Row (Pill Badges):**
    - `Posts` count, `Followers` count (has `data-followers-count` for live JS update), `Following` count — each rendered as a crisp `#F4F4F5` pill (`border-radius: 9999px; padding: 6px 14px; font-variant-numeric: tabular-nums; #111111`).
  - **Primary Action Slot:**
    - **Own Profile:** `.btn-lime` pill (`"Edit Profile"` with SVG pencil icon).
    - **Other User (Authenticated):** **No-reload Follow / Following pill** (`aria-pressed="true|false"`, `data-follow-url`, `.btn-lime` `"Follow"` <-> `.btn-outline` `"Following"`). Toggling immediately updates both the button and the `Followers` count pill without a page reload.
    - **Anonymous Visitor:** `.btn-outline` pill `"Log in to Follow"` linking to `/login/?next=...`.

---

## 2. Edit Profile Form & Safe Image Upload Preview

Whether rendered on `/profile/edit/` or as a dedicated card section on own profile:
- **Surface:** Glass-framed solid `#FCFFFF` card (`max-width: 680px; margin: 0 auto;`).
- **Avatar Upload & Safe Preview:**
  - Shows current avatar (`88px` circle) next to file picker.
  - Explicit `<label for="id_avatar">` styled as `.btn-outline` pill (`"Choose new avatar"`, `cursor: pointer`) + helper note (`"PNG, JPG, WebP up to 5MB"` in `#52525B`).
  - **Safe Client-Side Preview Rules:**
    - Validate `file.type` against allowlist (`image/jpeg`, `image/png`, `image/webp`, `image/gif`) and `file.size <= 5 * 1024 * 1024`.
    - If invalid, reject immediately, clear the file input, and announce the error in a `role="alert"` container (`#FEF2F2` / `#DC2626`).
    - If valid, preview safely via `URL.createObjectURL(file)` assigned to `<img src>` (`alt="Selected avatar preview"`) and revoke the previous blob URL on change/unload. Never inject filenames or data into `innerHTML`.
    - Optional `"Remove avatar"` checkbox/button with explicit `<label>`.
- **Bio Field:**
  - Explicit `<label for="id_bio">Bio</label>` above `<textarea id="id_bio" rows="4" maxlength="300">`.
  - Live character counter (`0 / 300` in `#52525B`).
- **Action Row:**
  - `"Cancel"` (`.btn-outline`, returns to profile) + `"Save Profile"` (`.btn-lime`, shows SVG spinner + `aria-busy="true"` during submit).

---

## 3. User Posts Stream

- Section heading (`h2`, `Space Grotesk`, `#FCFFFF` `>= 24px` over `#EE5001` canvas, e.g., `"Posts by @alex"` with count pill).
- Calm `#FCFFFF` `.pulse-card` post list (`gap: 20px`), supporting **no-reload Like pill**, comment link, detail link, and owner quick-links (`"Edit"` / `"Delete"` via `post_detail`).

---

## 4. States Matrix (Loading, Empty, Error)

| State | Trigger | UI Representation |
|-------|---------|-------------------|
| **Loading (Save / Toggle)** | Saving profile changes or toggling Follow/Like | Action button disables with 16x16 SVG spinner + `aria-busy="true"` |
| **Empty Bio** | User hasn't set a bio yet | Subtle `#52525B` helper line (`"No bio added yet."`); on own profile, `"Add a bio"` link in `#B83A00` |
| **Empty Posts** | User has published 0 posts | Calm `#FCFFFF` card with 40x40 SVG document/spark icon in `#C8FD03` badge, `"@username hasn't posted yet"`, and (on own profile) `.btn-lime` `"Create Your First Post"` CTA |
| **Save Success** | Profile updated successfully | `#F0FDF4` banner (`border: 1.5px solid #15803D`, `#15803D` check SVG + `"Profile updated"`, `role="status"`) |
| **Upload / Save / Network Error** | Oversized or non-image avatar, bio > 300 chars, or failed Follow/Like fetch | `#FEF2F2` `role="alert"` inline banner (`#DC2626`) + per-field error text; async Follow reverts both button state and follower count |
