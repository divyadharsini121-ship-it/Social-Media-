# Page Spec: Home (`home.md`)

> **Extends:** `design-system/pulse/MASTER.md`
> **Purpose:** Primary Pulse landing & home feed experience combining high-energy Tangerine/Lime editorial branding with calm, readable `#FCFFFF` feed cards and zero-reload interactions.

---

## 1. Layout & Visual Architecture

### Top Navigation
- Uses the global floating frosted-glass pill navbar (`MASTER.md §4B`), `Home` nav link highlighted in `#C8FD03` Acid Lime pill with `#111111` ink.

### Hero Section (Brand Signature)
- **Canvas:** `#EE5001` Tangerine Orange full-bleed upper band (`position: relative; overflow: hidden;`).
- **Kinetic Streaks:** 2–3 layered `.pulse-streak` CSS gradient streaks (`#C8FD03`, `filter: blur(26px)`, `aria-hidden="true"`) angling behind the wordmark. Disabled/static under `prefers-reduced-motion: reduce`.
- **Wordmark:** Huge `PULSE` display wordmark in `Space Grotesk` (`700`, `clamp(4.25rem, 13vw, 9.5rem)`, `#FCFFFF`, `line-height: 0.88`, `letter-spacing: -0.04em`).
- **Glass Accent Pill Bar:** Directly below the wordmark, a rounded frosted-glass card (`background: rgba(252, 255, 255, 0.88); backdrop-filter: blur(16px); border-radius: 9999px` on desktop / `24px` on `375px` mobile; `#111111` text for `> 14:1` contrast):
  - Small `#C8FD03` status dot + crisp 1-line tagline (e.g., *"Real-time thoughts, visual drops, and creator conversations."*).
  - Quick CTA pill:
    - **Authenticated:** `"Explore Feed"` (`.btn-outline`) + `"My Profile"` (`.btn-dark`).
    - **Anonymous:** `"Join Pulse"` (`.btn-lime` -> register) + `"Log in"` (`.btn-outline`).

### Main Feed Grid (`max-width: 1152px`)
- **`>= 1024px` (Laptop / Desktop):** 2-column CSS Grid (`grid-template-columns: minmax(0, 1fr) 340px; gap: 24px; align-items: start;`).
- **`375px` & `768px` (Mobile / Tablet):** Single column stack (`16px` mobile / `24px` tablet outer padding). Suggested Creators rail renders cleanly below the composer (or after the first feed slice) with zero horizontal overflow.

---

## 2. Section & Component Overrides

### A. Post Composer Card (Main Column Top)
- **Authenticated State:** Solid `#FCFFFF` `.pulse-card` (`border-radius: 24px; padding: 24px;`).
  - Header: Current user `40px` avatar + `"Create a post"` (`h2`, `Space Grotesk`).
  - **Content Field:**
    - Explicit `<label for="id_content">What's moving today?</label>` (`#111111`, `font-weight: 600`).
    - `<textarea id="id_content" rows="3" maxlength="1000">` with soft border, `:focus-visible` Acid Lime outline, and live character counter (`0 / 1000` in `#52525B`, turning `#DC2626` if exceeded).
  - **Image Upload Field:**
    - Explicit `<label for="id_image">` styled as a `.btn-outline` pill trigger with SVG photo icon (`"Add image"`, `cursor: pointer`) + helper note (`"PNG, JPG, WebP up to 5MB"` in `#52525B`).
    - Client-side live preview thumbnail (`border-radius: 16px`, `max-height: 240px`, `object-fit: cover`) with an accessible `"Remove image"` pill button (`aria-label="Remove selected image"`).
  - **Submit Row:** Right-aligned `.btn-lime` pill (`"Publish"` + SVG send/arrow icon). Shows inline spinner and `aria-busy="true"` during form submission.
- **Anonymous State:** Glass-framed `#FCFFFF` card inviting sign-in/registration with `"Create Account"` (`.btn-lime`) and `"Log in"` (`.btn-outline`).

### B. Feed Post Cards (`.pulse-card`)
- Calm solid `#FCFFFF` cards (`gap: 20px` vertical stack).
- **Card Header:**
  - Clickable `44px` circular avatar + author username (`Space Grotesk` `600`, `#111111`) + `@handle` & relative timestamp (`DM Sans`, `#52525B`).
  - Owner badge or subtle `"Your post"` pill (`#F4F4F5`) when `post.author == request.user`.
- **Card Body:**
  - Clean `16px` `DM Sans` copy (`line-height: 1.6`, `#111111`, `overflow-wrap: anywhere`).
  - Optional post image (`border-radius: 16px`, `max-height: 460px`, `width: 100%`, `object-fit: cover`, descriptive `alt`).
- **Card Footer (Action Bar):**
  - **No-Reload Like Button:** Pill button (`min-height: 40px`, `border-radius: 9999px`, `cursor: pointer`, `aria-pressed="true|false"`, `data-like-url`). Heart SVG (`20x20`) + `tabular-nums` count. Active liked state switches to `#C8FD03` fill with `#111111` bold ink.
  - **Comments Link Pill:** Outlined pill (`min-height: 40px`) with speech-bubble SVG + comment count linking to `post_detail`.
  - **Open Detail Link:** `"Read thread"` link (`#B83A00`, `font-weight: 600`) with arrow SVG.

### C. Suggested Creators Rail (Right Sidebar, `position: sticky; top: 96px;` on `>= 1024px`)
- Calm `#FCFFFF` `.pulse-card`.
- Header: `"Suggested Creators"` (`h2`) + `#C8FD03` pill badge (`"Active"`).
- Creator Rows (3–5 items):
  - `40px` avatar + username link (`#111111`) + `@handle · N followers` (`#52525B`).
  - **No-Reload Follow Toggle Pill:** `min-height: 40px`, `min-width: 104px`, `aria-pressed="true|false"`, `data-follow-url`. Unfollowed = `.btn-lime` (`"Follow"`); Followed = `.btn-outline` (`"Following"`).

---

## 3. States Matrix (Loading, Empty, Error)

| State | Trigger | UI Representation |
|-------|---------|-------------------|
| **Loading (Feed / Toggle)** | Post publish or async Like/Follow fetch in flight | Button sets `disabled` + `aria-busy="true"` with rotating 16x16 SVG spinner; optional `#F4F4F5` skeleton card bars when refreshing feed |
| **Empty Feed** | Authenticated user follows nobody yet or 0 posts exist | Calm `#FCFFFF` card with centered 40x40 SVG spark icon inside `#C8FD03` badge, `"Nothing in your feed yet"`, `"Publish the first pulse above or discover active creators."`, and `.btn-lime` `"Explore Creators"` CTA |
| **Empty Suggestions** | All suggested users already followed or no other users | Concise `#52525B` message inside sidebar card + `.btn-outline` `"Search People"` link |
| **Validation / Form Error** | Empty post, `> 1000` chars, invalid/oversized image (`> 5MB`) | `#FEF2F2` inline alert banner (`border: 1.5px solid #DC2626`, `role="alert"`) above submit + field-level error message |
| **Async Network Error** | Like or Follow `fetch()` fails / returns non-2xx | Optimistic state reverts immediately; floating/inline `#FEF2F2` `role="alert"` toast at top of feed (`"Could not update action. Please try again."`) |
