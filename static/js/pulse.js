/**
 * Pulse Interactive Behavior (Progressive Enhancement)
 * Handles:
 *  - CSRF token lookup (meta tag + cookie fallback)
 *  - No-reload Like/Unlike toggle ([data-like-btn])
 *  - No-reload Follow/Unfollow toggle ([data-follow-btn])
 *  - AJAX comment creation & deletion on post_detail.html (XSS-safe textContent)
 *  - Client-side safe image preview (URL.createObjectURL + type/size check)
 *  - Live character counters, password visibility toggle, mobile nav, and toasts
 */

(function () {
  'use strict';

  const ALLOWED_IMAGE_TYPES = new Set([
    'image/jpeg',
    'image/png',
    'image/webp',
    'image/gif',
  ]);
  const MAX_IMAGE_BYTES = 5 * 1024 * 1024;

  // ---------------------------------------------------------------------------
  // CSRF Token Lookup (meta tag first, cookie fallback)
  // ---------------------------------------------------------------------------
  function getCookie(name) {
    if (!document.cookie) return '';
    const pairs = document.cookie.split(';');
    for (let i = 0; i < pairs.length; i += 1) {
      const part = pairs[i].trim();
      if (part.startsWith(name + '=')) {
        return decodeURIComponent(part.slice(name.length + 1));
      }
    }
    return '';
  }

  function getCsrfToken() {
    const meta = document.querySelector('meta[name="csrf-token"]');
    if (meta && meta.getAttribute('content')) {
      return meta.getAttribute('content');
    }
    return getCookie('csrftoken');
  }

  // ---------------------------------------------------------------------------
  // Dismissible Toast / Alert System (Safe DOM construction via textContent)
  // ---------------------------------------------------------------------------
  function createSvgIcon(paths, size) {
    const svgNS = 'http://www.w3.org/2000/svg';
    const svg = document.createElementNS(svgNS, 'svg');
    svg.setAttribute('viewBox', '0 0 24 24');
    svg.setAttribute('width', String(size || 20));
    svg.setAttribute('height', String(size || 20));
    svg.setAttribute('fill', 'none');
    svg.setAttribute('stroke', 'currentColor');
    svg.setAttribute('stroke-width', '2');
    svg.setAttribute('stroke-linecap', 'round');
    svg.setAttribute('stroke-linejoin', 'round');
    svg.setAttribute('aria-hidden', 'true');
    paths.forEach((d) => {
      const p = document.createElementNS(svgNS, 'path');
      p.setAttribute('d', d);
      svg.appendChild(p);
    });
    return svg;
  }

  function showToast(message, type, actionLink) {
    const region = document.getElementById('pulse-toast-region');
    if (!region) return;

    const alertEl = document.createElement('div');
    alertEl.className = 'pulse-alert ' + (type === 'error' ? 'pulse-alert--error' : type === 'success' ? 'pulse-alert--success' : 'pulse-alert--info');
    alertEl.setAttribute('role', type === 'error' ? 'alert' : 'status');

    const content = document.createElement('div');
    content.className = 'pulse-alert-content';

    const icon = createSvgIcon(
      type === 'error'
        ? ['M12 9v4', 'M12 17h.01', 'M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z']
        : ['M20 6L9 17l-5-5'],
      18
    );
    content.appendChild(icon);

    const textSpan = document.createElement('span');
    textSpan.textContent = message;
    content.appendChild(textSpan);

    if (actionLink && actionLink.href && actionLink.label) {
      const link = document.createElement('a');
      link.href = actionLink.href;
      link.className = 'pulse-inline-link';
      link.textContent = actionLink.label;
      content.appendChild(link);
    }

    const dismissBtn = document.createElement('button');
    dismissBtn.type = 'button';
    dismissBtn.className = 'pulse-alert-dismiss';
    dismissBtn.setAttribute('aria-label', 'Dismiss message');
    dismissBtn.appendChild(createSvgIcon(['M18 6L6 18', 'M6 6l12 12'], 16));
    dismissBtn.addEventListener('click', () => alertEl.remove());

    alertEl.appendChild(content);
    alertEl.appendChild(dismissBtn);

    region.prepend(alertEl);

    if (type !== 'error') {
      window.setTimeout(() => {
        if (alertEl.parentNode) alertEl.remove();
      }, 5000);
    }
  }

  function initToastDismissals() {
    document.addEventListener('click', (event) => {
      const btn = event.target.closest('[data-dismiss-alert]');
      if (!btn) return;
      const alertBox = btn.closest('.pulse-alert');
      if (alertBox) alertBox.remove();
    });
  }

  // ---------------------------------------------------------------------------
  // Mobile Navigation Menu Toggle
  // ---------------------------------------------------------------------------
  function initMobileNav() {
    const toggle = document.querySelector('[data-nav-toggle]');
    const panel = document.getElementById('mobile-nav-panel');
    if (!toggle || !panel) return;

    function setOpen(isOpen) {
      toggle.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
      panel.hidden = !isOpen;
    }

    toggle.addEventListener('click', () => {
      const expanded = toggle.getAttribute('aria-expanded') === 'true';
      setOpen(!expanded);
    });

    document.addEventListener('keydown', (event) => {
      if (event.key === 'Escape' && toggle.getAttribute('aria-expanded') === 'true') {
        setOpen(false);
        toggle.focus();
      }
    });

    document.addEventListener('click', (event) => {
      if (
        toggle.getAttribute('aria-expanded') === 'true' &&
        !event.target.closest('.pulse-nav-wrap')
      ) {
        setOpen(false);
      }
    });
  }

  // ---------------------------------------------------------------------------
  // No-Reload Like / Unlike Toggle
  // ---------------------------------------------------------------------------
  function initLikeButtons() {
    document.addEventListener('click', async (event) => {
      const btn = event.target.closest('[data-like-btn]');
      if (!btn || btn.disabled) return;

      const url = btn.getAttribute('data-like-url');
      if (!url) return;

      const loginUrl = btn.getAttribute('data-login-url') || '/login/';
      const countEl = btn.querySelector('[data-like-count]');

      btn.disabled = true;
      btn.setAttribute('aria-busy', 'true');
      btn.classList.add('is-loading');

      try {
        const response = await fetch(url, {
          method: 'POST',
          headers: {
            'X-CSRFToken': getCsrfToken(),
            'X-Requested-With': 'XMLHttpRequest',
          },
          credentials: 'same-origin',
        });

        if (response.status === 401) {
          const nextParam = encodeURIComponent(window.location.pathname + window.location.search);
          showToast('Please log in to like posts.', 'error', {
            href: loginUrl + '?next=' + nextParam,
            label: 'Log in',
          });
          return;
        }

        if (!response.ok) {
          throw new Error('Request failed with status ' + response.status);
        }

        const data = await response.json();
        const isLiked = Boolean(data.liked);

        btn.classList.toggle('is-liked', isLiked);
        btn.setAttribute('aria-pressed', isLiked ? 'true' : 'false');
        btn.setAttribute('aria-label', isLiked ? 'Unlike post' : 'Like post');

        if (countEl && typeof data.likes_count === 'number') {
          countEl.textContent = String(data.likes_count);
        }
      } catch (err) {
        showToast('Could not update like. Please try again.', 'error');
      } finally {
        btn.disabled = false;
        btn.setAttribute('aria-busy', 'false');
        btn.classList.remove('is-loading');
      }
    });
  }

  // ---------------------------------------------------------------------------
  // No-Reload Follow / Unfollow Toggle
  // ---------------------------------------------------------------------------
  function updateFollowButtonUI(btn, isFollowing) {
    btn.setAttribute('aria-pressed', isFollowing ? 'true' : 'false');
    btn.classList.toggle('is-following', isFollowing);
    btn.classList.toggle('btn-outline', isFollowing);
    btn.classList.toggle('btn-lime', !isFollowing);

    const labelEl = btn.querySelector('[data-follow-label]');
    if (labelEl) {
      labelEl.textContent = isFollowing ? 'Following' : 'Follow';
    }

    const iconPlus = btn.querySelector('[data-icon-plus]');
    const iconCheck = btn.querySelector('[data-icon-check]');
    if (iconPlus) iconPlus.style.display = isFollowing ? 'none' : '';
    if (iconCheck) iconCheck.style.display = isFollowing ? '' : 'none';
  }

  function initFollowButtons() {
    document.addEventListener('click', async (event) => {
      const btn = event.target.closest('[data-follow-btn]');
      if (!btn || btn.disabled) return;

      const url = btn.getAttribute('data-follow-url');
      if (!url) return;

      const targetUsername = btn.getAttribute('data-username');
      const loginUrl = btn.getAttribute('data-login-url') || '/login/';

      btn.disabled = true;
      btn.setAttribute('aria-busy', 'true');
      btn.classList.add('is-loading');

      try {
        const response = await fetch(url, {
          method: 'POST',
          headers: {
            'X-CSRFToken': getCsrfToken(),
            'X-Requested-With': 'XMLHttpRequest',
          },
          credentials: 'same-origin',
        });

        const data = await response.json().catch(() => ({}));

        if (response.status === 401) {
          const nextParam = encodeURIComponent(window.location.pathname + window.location.search);
          showToast(data.error || 'Please log in to follow creators.', 'error', {
            href: loginUrl + '?next=' + nextParam,
            label: 'Log in',
          });
          return;
        }

        if (!response.ok) {
          showToast(data.error || 'Could not update follow status. Please try again.', 'error');
          return;
        }

        const isFollowing = Boolean(data.following);

        // Sync every follow button and follower count for this username on the page
        if (targetUsername) {
          document.querySelectorAll('[data-follow-btn]').forEach((otherBtn) => {
            if (otherBtn.getAttribute('data-username') === targetUsername) {
              updateFollowButtonUI(otherBtn, isFollowing);
            }
          });

          if (typeof data.followers_count === 'number') {
            document.querySelectorAll('[data-followers-count]').forEach((countEl) => {
              const forUser = countEl.getAttribute('data-followers-count');
              if (!forUser || forUser === targetUsername) {
                countEl.textContent = String(data.followers_count);
              }
            });
          }
        } else {
          updateFollowButtonUI(btn, isFollowing);
        }
      } catch (err) {
        showToast('Network error while updating follow status. Please try again.', 'error');
      } finally {
        btn.disabled = false;
        btn.setAttribute('aria-busy', 'false');
        btn.classList.remove('is-loading');
      }
    });
  }

  // ---------------------------------------------------------------------------
  // Progressive-Enhancement AJAX Comments (Create & Delete)
  // ---------------------------------------------------------------------------
  function updateCommentsCountUI(count) {
    document.querySelectorAll('[data-comments-count]').forEach((el) => {
      el.textContent = String(count);
    });
    document.querySelectorAll('[data-comments-word]').forEach((el) => {
      el.textContent = count === 1 ? 'comment' : 'comments';
    });
  }

  function buildCommentElement(data, deleteUrlTemplate) {
    const item = document.createElement('article');
    item.className = 'comment-item';
    item.setAttribute('data-comment-item', String(data.id));

    const header = document.createElement('div');
    header.className = 'comment-item-header';

    const authorWrap = document.createElement('div');
    authorWrap.className = 'comment-item-author';

    const avatar = document.createElement('span');
    avatar.className = 'pulse-avatar pulse-avatar--36';
    avatar.setAttribute('aria-hidden', 'true');
    avatar.textContent = (data.author || '?').slice(0, 1).toUpperCase();

    const meta = document.createElement('div');
    const authorLink = document.createElement('a');
    authorLink.href = '/u/' + encodeURIComponent(data.author) + '/';
    authorLink.className = 'post-card-username';
    authorLink.textContent = data.author;

    const sub = document.createElement('div');
    sub.className = 'post-card-submeta';
    const handleSpan = document.createElement('span');
    handleSpan.textContent = '@' + data.author + ' · Just now';
    sub.appendChild(handleSpan);

    meta.appendChild(authorLink);
    meta.appendChild(sub);

    authorWrap.appendChild(avatar);
    authorWrap.appendChild(meta);
    header.appendChild(authorWrap);

    if (deleteUrlTemplate) {
      const delForm = document.createElement('form');
      delForm.method = 'post';
      delForm.action = deleteUrlTemplate.replace('/0/', '/' + String(data.id) + '/');
      delForm.setAttribute('data-comment-delete-form', '');

      const csrfInput = document.createElement('input');
      csrfInput.type = 'hidden';
      csrfInput.name = 'csrfmiddlewaretoken';
      csrfInput.value = getCsrfToken();
      delForm.appendChild(csrfInput);

      const delBtn = document.createElement('button');
      delBtn.type = 'submit';
      delBtn.className = 'btn-pill btn-pill--sm btn-danger-outline';
      delBtn.setAttribute('aria-label', 'Delete comment');
      delBtn.appendChild(createSvgIcon(['M3 6h18', 'M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6', 'M8 6V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2'], 15));
      const delText = document.createElement('span');
      delText.textContent = 'Delete';
      delBtn.appendChild(delText);

      delForm.appendChild(delBtn);
      header.appendChild(delForm);
    }

    const bodyEl = document.createElement('p');
    bodyEl.className = 'comment-item-body';
    bodyEl.textContent = data.body;

    item.appendChild(header);
    item.appendChild(bodyEl);
    return item;
  }

  function initAjaxComments() {
    const form = document.querySelector('[data-comment-form]');
    const list = document.querySelector('[data-comments-list]');
    const errorBox = document.querySelector('[data-comment-error]');

    function setCommentError(msg) {
      if (!errorBox) return;
      if (!msg) {
        errorBox.hidden = true;
        errorBox.textContent = '';
      } else {
        errorBox.textContent = msg;
        errorBox.hidden = false;
      }
    }

    if (form && list) {
      form.addEventListener('submit', async (event) => {
        event.preventDefault();
        setCommentError('');

        const textarea = form.querySelector('textarea[name="body"]');
        const submitBtn = form.querySelector('button[type="submit"]');
        const bodyVal = textarea ? textarea.value.trim() : '';

        if (!bodyVal) {
          setCommentError('Comment cannot be empty.');
          if (textarea) textarea.focus();
          return;
        }

        if (submitBtn) {
          submitBtn.disabled = true;
          submitBtn.setAttribute('aria-busy', 'true');
          submitBtn.classList.add('is-loading');
        }

        try {
          const response = await fetch(form.action, {
            method: 'POST',
            headers: {
              'X-CSRFToken': getCsrfToken(),
              'X-Requested-With': 'XMLHttpRequest',
            },
            body: new FormData(form),
            credentials: 'same-origin',
          });

          const data = await response.json().catch(() => ({}));

          if (response.status === 401) {
            showToast('Please log in to comment.', 'error');
            return;
          }

          if (response.status === 400) {
            const firstErr =
              data.errors && data.errors.body && data.errors.body[0]
                ? data.errors.body[0]
                : 'Please check your comment and try again.';
            setCommentError(firstErr);
            return;
          }

          if (!response.ok) {
            throw new Error('Failed with status ' + response.status);
          }

          const emptyEl = document.querySelector('[data-comments-empty]');
          if (emptyEl) emptyEl.hidden = true;

          const deleteTemplate = form.getAttribute('data-delete-url-template') || '';
          const commentNode = buildCommentElement(data, deleteTemplate);
          list.appendChild(commentNode);

          if (typeof data.comments_count === 'number') {
            updateCommentsCountUI(data.comments_count);
          }

          form.reset();
          if (textarea) {
            textarea.dispatchEvent(new Event('input', { bubbles: true }));
          }
          showToast('Comment posted.', 'success');
        } catch (err) {
          setCommentError('Could not post comment. Please try again.');
        } finally {
          if (submitBtn) {
            submitBtn.disabled = false;
            submitBtn.setAttribute('aria-busy', 'false');
            submitBtn.classList.remove('is-loading');
          }
        }
      });
    }

    if (list) {
      list.addEventListener('submit', async (event) => {
        const delForm = event.target.closest('[data-comment-delete-form]');
        if (!delForm) return;
        event.preventDefault();

        const submitBtn = delForm.querySelector('button[type="submit"]');
        const commentItem = delForm.closest('[data-comment-item]');

        if (submitBtn) {
          submitBtn.disabled = true;
          submitBtn.setAttribute('aria-busy', 'true');
        }

        try {
          const response = await fetch(delForm.action, {
            method: 'POST',
            headers: {
              'X-CSRFToken': getCsrfToken(),
              'X-Requested-With': 'XMLHttpRequest',
            },
            body: new FormData(delForm),
            credentials: 'same-origin',
          });

          if (!response.ok) {
            throw new Error('Delete failed');
          }

          const data = await response.json();
          if (data.deleted) {
            if (commentItem) commentItem.remove();
            if (typeof data.comments_count === 'number') {
              updateCommentsCountUI(data.comments_count);
              if (data.comments_count === 0) {
                const emptyEl = document.querySelector('[data-comments-empty]');
                if (emptyEl) emptyEl.hidden = false;
              }
            }
            showToast('Comment deleted.', 'success');
          }
        } catch (err) {
          if (submitBtn) {
            submitBtn.disabled = false;
            submitBtn.setAttribute('aria-busy', 'false');
          }
          showToast('Could not delete comment. Please try again.', 'error');
        }
      });
    }
  }

  // ---------------------------------------------------------------------------
  // Client-Side Image Preview (URL.createObjectURL + safe validation)
  // ---------------------------------------------------------------------------
  function initImagePreviews() {
    document.querySelectorAll('[data-image-input]').forEach((input) => {
      const container = input.closest('[data-image-upload]');
      if (!container) return;

      const previewBox = container.querySelector('[data-image-preview-box]');
      const previewImg = container.querySelector('[data-image-preview-img]');
      const clearBtn = container.querySelector('[data-image-clear-btn]');
      const errorBox = container.querySelector('[data-image-error]');
      const clearCheckbox = container.querySelector('[data-image-clear-checkbox]');
      let activeBlobUrl = null;

      function revokeActiveBlob() {
        if (activeBlobUrl) {
          URL.revokeObjectURL(activeBlobUrl);
          activeBlobUrl = null;
        }
      }

      function showUploadError(msg) {
        if (!errorBox) return;
        if (!msg) {
          errorBox.hidden = true;
          errorBox.textContent = '';
        } else {
          errorBox.textContent = msg;
          errorBox.hidden = false;
        }
      }

      input.addEventListener('change', () => {
        showUploadError('');
        const file = input.files && input.files[0];

        if (!file) {
          revokeActiveBlob();
          if (previewBox && !previewBox.dataset.existingSrc) {
            previewBox.hidden = true;
          }
          return;
        }

        if (!ALLOWED_IMAGE_TYPES.has(file.type)) {
          input.value = '';
          revokeActiveBlob();
          showUploadError('Unsupported file type. Please choose a JPEG, PNG, WEBP, or GIF image.');
          return;
        }

        if (file.size > MAX_IMAGE_BYTES) {
          input.value = '';
          revokeActiveBlob();
          showUploadError('Image is larger than 5 MB. Please choose a smaller file.');
          return;
        }

        revokeActiveBlob();
        activeBlobUrl = URL.createObjectURL(file);

        if (previewImg) {
          previewImg.src = activeBlobUrl;
        }
        if (previewBox) {
          previewBox.hidden = false;
        }
        if (clearCheckbox) {
          clearCheckbox.checked = false;
        }
      });

      if (clearBtn) {
        clearBtn.addEventListener('click', () => {
          input.value = '';
          revokeActiveBlob();
          showUploadError('');
          if (previewImg && previewBox && previewBox.dataset.existingSrc) {
            previewImg.src = previewBox.dataset.existingSrc;
          } else if (previewBox) {
            previewBox.hidden = true;
            if (previewImg) previewImg.removeAttribute('src');
          }
        });
      }

      window.addEventListener('pagehide', revokeActiveBlob);
    });
  }

  // ---------------------------------------------------------------------------
  // Live Character Counters, Password Toggle, Form Submit Loading & Search Clear
  // ---------------------------------------------------------------------------
  function initCharCounters() {
    document.querySelectorAll('[data-char-counter]').forEach((counter) => {
      const targetId = counter.getAttribute('data-char-counter');
      const input = document.getElementById(targetId);
      if (!input) return;

      const max = parseInt(input.getAttribute('maxlength') || '0', 10);

      function update() {
        const len = input.value.length;
        counter.textContent = max ? len + ' / ' + max : String(len);
        counter.classList.toggle('is-limit', max > 0 && len >= max);
      }

      input.addEventListener('input', update);
      update();
    });
  }

  function initPasswordToggles() {
    document.querySelectorAll('[data-password-toggle]').forEach((btn) => {
      const targetId = btn.getAttribute('data-password-toggle');
      const input = document.getElementById(targetId);
      if (!input) return;

      btn.addEventListener('click', () => {
        const show = input.type === 'password';
        input.type = show ? 'text' : 'password';
        btn.setAttribute('aria-pressed', show ? 'true' : 'false');
        btn.setAttribute('aria-label', show ? 'Hide password' : 'Show password');
        const eyeOpen = btn.querySelector('[data-eye-open]');
        const eyeClosed = btn.querySelector('[data-eye-closed]');
        if (eyeOpen) eyeOpen.style.display = show ? 'none' : '';
        if (eyeClosed) eyeClosed.style.display = show ? '' : 'none';
      });
    });
  }

  function initLoadingForms() {
    document.querySelectorAll('[data-loading-form]').forEach((form) => {
      form.addEventListener('submit', () => {
        if (typeof form.checkValidity === 'function' && !form.checkValidity()) {
          return;
        }
        const submitBtn = form.querySelector('button[type="submit"][data-submit-btn]');
        if (!submitBtn) return;

        submitBtn.disabled = true;
        submitBtn.setAttribute('aria-busy', 'true');
        submitBtn.classList.add('is-loading');

        const labelEl = submitBtn.querySelector('[data-submit-label]');
        const loadingText = submitBtn.getAttribute('data-loading-text');
        if (labelEl && loadingText) {
          labelEl.textContent = loadingText;
        }
      });
    });
  }

  function initSearchClear() {
    document.querySelectorAll('[data-search-clear]').forEach((btn) => {
      const input = document.getElementById('id_q');
      if (!input) return;
      btn.addEventListener('click', () => {
        input.value = '';
        input.focus();
      });
    });
  }

  // ---------------------------------------------------------------------------
  // Initialize on DOMContentLoaded
  // ---------------------------------------------------------------------------
  document.addEventListener('DOMContentLoaded', () => {
    initToastDismissals();
    initMobileNav();
    initLikeButtons();
    initFollowButtons();
    initAjaxComments();
    initImagePreviews();
    initCharCounters();
    initPasswordToggles();
    initLoadingForms();
    initSearchClear();
  });
})();
