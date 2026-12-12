# Page Spec: Post Detail (`post_detail.md`)

> **Extends:** `design-system/pulse/MASTER.md`
> **Covers:** Post Detail (`/posts/<id>/`), Post Edit (`/posts/<id>/edit/`), and Delete Confirmation (`/posts/<id>/delete/`).
> **Purpose:** Focused, calm reading view for a single post, owner edit/delete controls, and chronological comment thread.

---

## 1. Layout & Visual Architecture

- **Focused Reading Column:** `max-width: 768px; margin: 0 auto;` centered over `#EE5001` canvas (`padding-top: 96px` desktop, `88px` mobile; `16px` mobile horizontal padding).
- **Back Navigation Pill:** Frosted-glass pill (`rgba(252, 255, 255, 0.88)`, `#111111` ink, `border-radius: 9999px`) with 20x20 left-arrow SVG (`"Back to Feed"`).

---

## 2. Full Post Card & Owner Controls

### Full Post Card (`.pulse-card` `#FCFFFF`, `border-radius: 24px; padding: 28px;` desktop / `20px` mobile)
- **Author & Actions Header:**
  - Left: `48px` circular avatar + author username link (`Space Grotesk` `700`, `#111111`) + `@handle` & full date/time (`#52525B`, plus `"Edited"` pill if `updated_at` differs from `created_at`).
  - Right (**Owner Only**, `post.author == request.user`):
    - `"Edit"` pill (`.btn-outline`, `min-height: 40px`, 16x16 SVG pencil icon).
    - `"Delete"` pill (`.btn-danger-outline`, `min-height: 40px`, 16x16 SVG trash icon).
- **Post Content:**
  - Comfortable editorial reading type (`1.0625rem` / `17px`, `line-height: 1.65`, `#111111`, `white-space: pre-line; overflow-wrap: anywhere;`).
  - Optional post image (`border-radius: 16px`, `width: 100%`, `max-height: 560px`, `object-fit: cover`, descriptive `alt`).
- **Engagement Bar:**
  - **No-Reload Like Pill:** `aria-pressed="true|false"`, `data-like-url`, Heart SVG + `tabular-nums` count. Active liked state uses `#C8FD03` bg + `#111111` bold ink.
  - **Comment Count Pill:** Neutral `#F4F4F5` badge with speech-bubble SVG + `"N comments"`.

### Owner Edit & Delete Views
- **Edit Form Card (`.pulse-card` `#FCFFFF`):**
  - Explicit `<label for="id_content">Post content</label>` above `<textarea id="id_content" rows="5" maxlength="1000">` + live counter (`0 / 1000`).
  - Optional image replacement/removal with explicit `<label for="id_image">` + safe `URL.createObjectURL` preview (`<= 5MB`, image MIME validated).
  - `"Cancel"` (`.btn-outline`) + `"Save Changes"` (`.btn-lime`, spinner + `aria-busy="true"` on submit).
- **Delete Confirmation Card (Glass-Framed `#FCFFFF`):**
  - Clear warning headline (`"Delete this post?"`), 1-line permanence notice (`"This post and its comments will be permanently removed."`), `"Cancel"` (`.btn-outline`) + `"Delete Post"` (`.btn-danger-outline` or high-contrast `#DC2626` solid pill with `#FCFFFF` text — `4.80:1` contrast).

---

## 3. Comments Thread & Comment Form

### Comment Composer (Inside `#FCFFFF` `.pulse-card`)
- **Authenticated User:**
  - Explicit `<label for="id_body">Add a comment</label>` above `<textarea id="id_body" rows="3" maxlength="500" required>`.
  - Live character counter (`0 / 500` in `#52525B`) + right-aligned `.btn-lime` pill (`"Post Comment"`).
- **Anonymous Visitor:**
  - Clean inline prompt (`"Join the conversation"` + `.btn-lime` `"Log in to comment"` linking to `/login/?next=...`).

### Comments List
- Section header (`h2`, `Space Grotesk`, `#111111`): `"Comments"` + `#C8FD03` count pill.
- Each comment item (`padding: 16px 0; border-top: 1px solid rgba(17, 17, 17, 0.08);`):
  - `36px` avatar + author username link (`#111111`) + `@handle · relative time` (`#52525B`).
  - Comment body (`0.9375rem` / `15px`, `line-height: 1.55`, `#111111`).

---

## 4. States Matrix (Loading, Empty, Error)

| State | Trigger | UI Representation |
|-------|---------|-------------------|
| **Loading (Like / Comment / Edit)** | Submitting comment, saving edit, or toggling like | Action pill shows `disabled` + `aria-busy="true"` + 16x16 SVG spinner |
| **Empty Comments** | `post.comments.count == 0` | Centered calm block inside comments card with SVG chat-bubble icon in `#C8FD03` circle + `"No comments yet. Start the conversation above."` |
| **Post Not Found (404)** | Invalid or deleted post ID | Calm `#FCFFFF` card over `#EE5001` canvas: `"Post not found"`, `"It may have been removed by its author."`, `.btn-lime` `"Back to Feed"` CTA |
| **Validation / Async Error** | Empty comment, > 500 chars, or failed Like `fetch()` | `#FEF2F2` `role="alert"` inline alert (`#DC2626`) directly beside the failing form or action bar |
