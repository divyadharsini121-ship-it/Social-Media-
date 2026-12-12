"""Automated QA, security, and end-to-end tests for the Pulse social media app."""

import shutil
import tempfile
from io import BytesIO
from pathlib import Path

from django.conf import settings
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.db import IntegrityError
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from PIL import Image

from .forms import CommentForm, PostForm, ProfileForm
from .models import Comment, Follow, Like, Post, Profile


def make_png_bytes(width=32, height=32, color=(238, 80, 1)):
    """Create valid in-memory PNG bytes using Pillow for safe upload tests."""
    img = Image.new('RGB', (width, height), color)
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    return buffer.getvalue()


def make_uploaded_png(name='sample.png', width=32, height=32):
    """Return a SimpleUploadedFile containing a valid PNG image."""
    return SimpleUploadedFile(
        name=name,
        content=make_png_bytes(width=width, height=height),
        content_type='image/png',
    )


class PulseTestMixin:
    """Shared helper mixin that isolates uploaded test media in a temp folder."""

    def setUp(self):
        super().setUp()
        self._temp_media_dir = tempfile.mkdtemp(prefix='pulse_test_media_')
        self._media_override = override_settings(MEDIA_ROOT=self._temp_media_dir)
        self._media_override.enable()

    def tearDown(self):
        self._media_override.disable()
        shutil.rmtree(self._temp_media_dir, ignore_errors=True)
        super().tearDown()


class AuthFlowTests(PulseTestMixin, TestCase):
    """Tests for registration, automatic profile creation, login, and POST-only logout."""

    def test_register_creates_user_and_profile_and_logs_in(self):
        # Submitting valid registration fields creates both User and Profile and logs in.
        response = self.client.post(
            reverse('register'),
            {
                'username': 'jordan',
                'email': 'jordan@example.com',
                'password1': 'PulseStrong99!',
                'password2': 'PulseStrong99!',
            },
        )
        self.assertRedirects(response, reverse('home'))

        user = User.objects.get(username='jordan')
        self.assertTrue(Profile.objects.filter(user=user).exists())
        self.assertEqual(int(self.client.session['_auth_user_id']), user.pk)

    def test_register_rejects_case_insensitive_duplicate_username(self):
        User.objects.create_user(username='Alex', password='PulseStrong99!')
        response = self.client.post(
            reverse('register'),
            {
                'username': 'alex',
                'email': 'alex2@example.com',
                'password1': 'PulseStrong99!',
                'password2': 'PulseStrong99!',
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'already taken')
        self.assertEqual(User.objects.count(), 1)

    def test_login_valid_and_open_redirect_protection(self):
        User.objects.create_user(username='maya', password='PulseStrong99!')

        # Valid login without next redirects to home.
        response = self.client.post(
            reverse('login'),
            {'username': 'maya', 'password': 'PulseStrong99!'},
        )
        self.assertRedirects(response, reverse('home'))
        self.client.logout()

        # External redirect target in `next` must be ignored for safety.
        response = self.client.post(
            reverse('login'),
            {
                'username': 'maya',
                'password': 'PulseStrong99!',
                'next': 'https://evil.example.com/phish',
            },
        )
        self.assertRedirects(response, reverse('home'))

    def test_logout_is_post_only(self):
        User.objects.create_user(username='leo', password='PulseStrong99!')
        self.client.login(username='leo', password='PulseStrong99!')

        # GET /logout/ must be rejected with 405 Method Not Allowed.
        get_response = self.client.get(reverse('logout'))
        self.assertEqual(get_response.status_code, 405)
        self.assertIn('_auth_user_id', self.client.session)

        # POST /logout/ logs the user out and redirects home.
        post_response = self.client.post(reverse('logout'))
        self.assertRedirects(post_response, reverse('home'))
        self.assertNotIn('_auth_user_id', self.client.session)


class TwoUserEndToEndFlowTests(PulseTestMixin, TestCase):
    """End-to-end journey covering two users interacting across feeds, search, follow, likes, and comments."""

    def setUp(self):
        super().setUp()
        self.user1 = User.objects.create_user(username='creator_one', password='PulseStrong99!')
        self.user1.profile.bio = 'Kinetic designer building colorful interfaces.'
        self.user1.profile.save()
        self.user2 = User.objects.create_user(username='viewer_two', password='PulseStrong99!')

    def test_two_user_social_journey(self):
        client1 = Client()
        client2 = Client()
        self.assertTrue(client1.login(username='creator_one', password='PulseStrong99!'))
        self.assertTrue(client2.login(username='viewer_two', password='PulseStrong99!'))

        # 1. User1 creates a post with text and a valid PNG image.
        create_resp = client1.post(
            reverse('post_create'),
            {
                'content': 'Launching our new Tangerine and Lime drop today!',
                'image': make_uploaded_png('launch.png'),
            },
        )
        post = Post.objects.get(author=self.user1)
        self.assertRedirects(create_resp, reverse('post_detail', args=[post.pk]))
        self.assertTrue(bool(post.image))

        # 2. Before following, User2 does NOT see User1's post on Home, but discovers it on Explore.
        home_before = client2.get(reverse('home'))
        self.assertEqual(home_before.status_code, 200)
        self.assertNotContains(home_before, post.content)

        explore_resp = client2.get(reverse('explore'))
        self.assertEqual(explore_resp.status_code, 200)
        self.assertContains(explore_resp, post.content)

        # 3. User2 searches for User1 by username and by bio keyword.
        search_by_name = client2.get(reverse('search'), {'q': 'creator_one'})
        self.assertEqual(search_by_name.status_code, 200)
        self.assertContains(search_by_name, 'creator_one')

        search_by_bio = client2.get(reverse('search'), {'q': 'Kinetic designer'})
        self.assertContains(search_by_bio, 'creator_one')

        # 4. User2 views User1's profile page.
        profile_resp = client2.get(reverse('profile', args=['creator_one']))
        self.assertEqual(profile_resp.status_code, 200)
        self.assertContains(profile_resp, post.content)

        # 5. User2 toggles Follow without reload via JSON API.
        follow_url = reverse('toggle_follow', args=['creator_one'])
        follow_on = client2.post(follow_url)
        self.assertEqual(follow_on.status_code, 200)
        self.assertJSONEqual(
            follow_on.content,
            {'following': True, 'followers_count': 1, 'following_count': 0},
        )

        # 6. Now User2 sees User1's post in their personalized Home feed.
        home_after = client2.get(reverse('home'))
        self.assertContains(home_after, post.content)

        # Unfollow and re-follow to confirm toggle works both ways.
        follow_off = client2.post(follow_url)
        self.assertJSONEqual(
            follow_off.content,
            {'following': False, 'followers_count': 0, 'following_count': 0},
        )
        client2.post(follow_url)

        # 7. User2 toggles Like and Unlike without reload via JSON API.
        like_url = reverse('toggle_like', args=[post.pk])
        like_on = client2.post(like_url)
        self.assertEqual(like_on.status_code, 200)
        self.assertJSONEqual(like_on.content, {'liked': True, 'likes_count': 1})

        like_off = client2.post(like_url)
        self.assertEqual(like_off.status_code, 200)
        self.assertJSONEqual(like_off.content, {'liked': False, 'likes_count': 0})

        # 8. User2 adds a comment via AJAX and then deletes their own comment.
        comment_create_url = reverse('comment_create', args=[post.pk])
        comment_resp = client2.post(
            comment_create_url,
            {'body': 'Love the contrast on this release!'},
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )
        self.assertEqual(comment_resp.status_code, 201)
        comment_data = comment_resp.json()
        self.assertEqual(comment_data['body'], 'Love the contrast on this release!')
        self.assertEqual(comment_data['author'], 'viewer_two')
        self.assertEqual(comment_data['comments_count'], 1)

        comment = Comment.objects.get(pk=comment_data['id'])
        comment_delete_url = reverse('comment_delete', args=[comment.pk])
        del_comment_resp = client2.post(
            comment_delete_url,
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )
        self.assertEqual(del_comment_resp.status_code, 200)
        self.assertJSONEqual(del_comment_resp.content, {'deleted': True, 'comments_count': 0})
        self.assertFalse(Comment.objects.filter(pk=comment.pk).exists())

        # 9. User1 edits their own post and then deletes it.
        edit_resp = client1.post(
            reverse('post_edit', args=[post.pk]),
            {'content': 'Updated launch copy with fresh details.'},
        )
        self.assertRedirects(edit_resp, reverse('post_detail', args=[post.pk]))
        post.refresh_from_db()
        self.assertEqual(post.content, 'Updated launch copy with fresh details.')

        delete_resp = client1.post(reverse('post_delete', args=[post.pk]))
        self.assertRedirects(delete_resp, reverse('home'))
        self.assertFalse(Post.objects.filter(pk=post.pk).exists())


class AuthorizationAndOwnershipTests(PulseTestMixin, TestCase):
    """Tests ensuring users cannot edit/delete others' content and guests cannot call protected routes."""

    def setUp(self):
        super().setUp()
        self.owner = User.objects.create_user(username='owner_u', password='PulseStrong99!')
        self.other = User.objects.create_user(username='other_u', password='PulseStrong99!')
        self.post = Post.objects.create(author=self.owner, content='Owner original post')
        self.comment = Comment.objects.create(
            post=self.post,
            author=self.owner,
            body='Owner comment',
        )

    def test_non_owner_gets_403_on_post_edit_delete_and_comment_delete(self):
        self.client.login(username='other_u', password='PulseStrong99!')

        self.assertEqual(self.client.get(reverse('post_edit', args=[self.post.pk])).status_code, 403)
        self.assertEqual(
            self.client.post(
                reverse('post_edit', args=[self.post.pk]),
                {'content': 'Hijacked content'},
            ).status_code,
            403,
        )
        self.assertEqual(self.client.get(reverse('post_delete', args=[self.post.pk])).status_code, 403)
        self.assertEqual(self.client.post(reverse('post_delete', args=[self.post.pk])).status_code, 403)
        self.assertEqual(
            self.client.post(reverse('comment_delete', args=[self.comment.pk])).status_code,
            403,
        )

        self.post.refresh_from_db()
        self.assertEqual(self.post.content, 'Owner original post')
        self.assertTrue(Comment.objects.filter(pk=self.comment.pk).exists())

    def test_unauthenticated_redirects_and_api_401_json(self):
        protected_gets = [
            reverse('post_create'),
            reverse('post_edit', args=[self.post.pk]),
            reverse('post_delete', args=[self.post.pk]),
            reverse('profile_edit'),
        ]
        for url in protected_gets:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 302, f'Expected login redirect for {url}')
            self.assertIn(reverse('login'), resp['Location'])

        protected_posts = [
            reverse('comment_create', args=[self.post.pk]),
            reverse('comment_delete', args=[self.comment.pk]),
            reverse('logout'),
        ]
        for url in protected_posts:
            resp = self.client.post(url)
            self.assertEqual(resp.status_code, 302, f'Expected login redirect for {url}')
            self.assertIn(reverse('login'), resp['Location'])

        like_resp = self.client.post(reverse('toggle_like', args=[self.post.pk]))
        self.assertEqual(like_resp.status_code, 401)
        self.assertJSONEqual(like_resp.content, {'error': 'Please log in to like posts.'})

        follow_resp = self.client.post(reverse('toggle_follow', args=[self.owner.username]))
        self.assertEqual(follow_resp.status_code, 401)
        self.assertJSONEqual(follow_resp.content, {'error': 'Please log in to follow users.'})


class SelfFollowPreventionTests(PulseTestMixin, TestCase):
    """Tests that self-following is blocked at the view, model clean(), and database constraint levels."""

    def setUp(self):
        super().setUp()
        self.user = User.objects.create_user(username='solo_user', password='PulseStrong99!')

    def test_api_self_follow_returns_400_json(self):
        self.client.login(username='solo_user', password='PulseStrong99!')
        resp = self.client.post(reverse('toggle_follow', args=['solo_user']))
        self.assertEqual(resp.status_code, 400)
        self.assertJSONEqual(resp.content, {'error': 'You cannot follow yourself.'})
        self.assertFalse(Follow.objects.filter(follower=self.user, following=self.user).exists())

    def test_follow_clean_and_db_constraint_prevent_self_follow(self):
        self_follow = Follow(follower=self.user, following=self.user)
        with self.assertRaises(ValidationError):
            self_follow.clean()

        with self.assertRaises(IntegrityError):
            Follow.objects.create(follower=self.user, following=self.user)


class CsrfEnforcementTests(PulseTestMixin, TestCase):
    """Tests verifying CSRF checks block missing-token POSTs and accept valid CSRF tokens."""

    def setUp(self):
        super().setUp()
        self.user1 = User.objects.create_user(username='csrf_one', password='PulseStrong99!')
        self.user2 = User.objects.create_user(username='csrf_two', password='PulseStrong99!')
        self.post = Post.objects.create(author=self.user2, content='CSRF target post')

    def test_csrf_blocks_missing_token_and_allows_valid_token(self):
        csrf_client = Client(enforce_csrf_checks=True)

        # Obtain initial CSRF cookie from the login page and log in with valid token.
        login_page = csrf_client.get(reverse('login'))
        csrf_token = login_page.cookies['csrftoken'].value
        login_resp = csrf_client.post(
            reverse('login'),
            {
                'username': 'csrf_one',
                'password': 'PulseStrong99!',
                'csrfmiddlewaretoken': csrf_token,
            },
        )
        self.assertRedirects(login_resp, reverse('home'))

        # Refresh CSRF token after login rotation.
        home_page = csrf_client.get(reverse('home'))
        valid_token = home_page.cookies['csrftoken'].value

        protected_endpoints = [
            (reverse('toggle_like', args=[self.post.pk]), {}, True),
            (reverse('toggle_follow', args=[self.user2.username]), {}, True),
            (reverse('post_create'), {'content': 'Valid CSRF post'}, False),
            (reverse('logout'), {}, False),
        ]

        # 1. Requests WITHOUT a CSRF token must all be rejected with 403.
        for url, payload, _ in protected_endpoints:
            blocked_resp = csrf_client.post(url, payload)
            self.assertEqual(
                blocked_resp.status_code,
                403,
                f'Expected 403 CSRF rejection without token on {url}',
            )

        # 2. Requests WITH a valid CSRF token succeed.
        like_ok = csrf_client.post(
            reverse('toggle_like', args=[self.post.pk]),
            HTTP_X_CSRFTOKEN=valid_token,
        )
        self.assertEqual(like_ok.status_code, 200)

        follow_ok = csrf_client.post(
            reverse('toggle_follow', args=[self.user2.username]),
            HTTP_X_CSRFTOKEN=valid_token,
        )
        self.assertEqual(follow_ok.status_code, 200)

        post_ok = csrf_client.post(
            reverse('post_create'),
            {'content': 'Valid CSRF post', 'csrfmiddlewaretoken': valid_token},
        )
        self.assertEqual(post_ok.status_code, 302)

        logout_ok = csrf_client.post(
            reverse('logout'),
            {'csrfmiddlewaretoken': valid_token},
        )
        self.assertRedirects(logout_ok, reverse('home'))


class ValidationAndSafeUploadTests(PulseTestMixin, TestCase):
    """Tests for whitespace rejection and strict image validation on PostForm, CommentForm, and ProfileForm."""

    def test_whitespace_only_post_and_comment_rejected(self):
        post_form = PostForm(data={'content': '   \n\t  '})
        self.assertFalse(post_form.is_valid())
        self.assertIn('content', post_form.errors)

        comment_form = CommentForm(data={'body': '   \t  '})
        self.assertFalse(comment_form.is_valid())
        self.assertIn('body', comment_form.errors)

        # End-to-end view check for whitespace comment (AJAX 400).
        user = User.objects.create_user(username='val_user', password='PulseStrong99!')
        post = Post.objects.create(author=user, content='Valid post')
        self.client.login(username='val_user', password='PulseStrong99!')
        ajax_resp = self.client.post(
            reverse('comment_create', args=[post.pk]),
            {'body': '   '},
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )
        self.assertEqual(ajax_resp.status_code, 400)
        self.assertIn('errors', ajax_resp.json())

    def test_invalid_and_oversized_uploads_rejected_on_post_and_profile_forms(self):
        user = User.objects.create_user(username='upload_user', password='PulseStrong99!')
        oversize_bytes = b'A' * (settings.MAX_IMAGE_SIZE_MB * 1024 * 1024 + 1)

        bad_files = [
            (
                'non-image bytes renamed .png',
                lambda: SimpleUploadedFile('fake.png', b'not really a png', content_type='image/png'),
            ),
            (
                'disallowed .txt extension',
                lambda: SimpleUploadedFile('notes.txt', b'plain text', content_type='text/plain'),
            ),
            (
                'disallowed .svg extension',
                lambda: SimpleUploadedFile(
                    'vector.svg',
                    b'<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>',
                    content_type='image/svg+xml',
                ),
            ),
            (
                'oversized >5MB file',
                lambda: SimpleUploadedFile('huge.png', oversize_bytes, content_type='image/png'),
            ),
            (
                'empty 0-byte .png file',
                lambda: SimpleUploadedFile('empty.png', b'', content_type='image/png'),
            ),
        ]

        for label, file_factory in bad_files:
            post_form = PostForm(
                data={'content': 'Post with bad upload'},
                files={'image': file_factory()},
            )
            self.assertFalse(post_form.is_valid(), f'PostForm should reject {label}')
            self.assertIn('image', post_form.errors, f'Expected image error on PostForm for {label}')

            profile_form = ProfileForm(
                data={'bio': 'Testing upload validation'},
                files={'avatar': file_factory()},
                instance=user.profile,
            )
            self.assertFalse(profile_form.is_valid(), f'ProfileForm should reject {label}')
            self.assertIn('avatar', profile_form.errors, f'Expected avatar error on ProfileForm for {label}')

    def test_valid_pillow_png_accepted_on_post_and_profile_forms(self):
        user = User.objects.create_user(username='good_upload', password='PulseStrong99!')

        post_form = PostForm(
            data={'content': 'Valid PNG upload'},
            files={'image': make_uploaded_png('valid_post.png')},
        )
        self.assertTrue(post_form.is_valid(), post_form.errors)

        profile_form = ProfileForm(
            data={'bio': 'Valid avatar bio'},
            files={'avatar': make_uploaded_png('valid_avatar.png')},
            instance=user.profile,
        )
        self.assertTrue(profile_form.is_valid(), profile_form.errors)


class XssEscapingAndFrontendSafetyTests(PulseTestMixin, TestCase):
    """Tests verifying HTML escaping in templates and safe textContent DOM rendering in JS."""

    def test_script_tags_are_escaped_in_post_comment_bio_and_search(self):
        xss_payload = '<script>alert("xss")</script>'
        user = User.objects.create_user(username='xss_author', password='PulseStrong99!')
        user.profile.bio = f'Bio {xss_payload}'
        user.profile.save()

        post = Post.objects.create(author=user, content=f'Post {xss_payload}')
        Comment.objects.create(post=post, author=user, body=f'Comment {xss_payload}')

        # Check home/explore/post_detail/profile/search HTML responses escape the payload.
        for url in [
            reverse('explore'),
            reverse('post_detail', args=[post.pk]),
            reverse('profile', args=[user.username]),
            f"{reverse('search')}?q={xss_payload}",
        ]:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 200)
            html = resp.content.decode('utf-8')
            self.assertNotIn(xss_payload, html, f'Unescaped script tag found in {url}')
            self.assertIn('&lt;script&gt;', html, f'Expected escaped script tag in {url}')

    def test_pulse_js_uses_safe_text_content_and_no_unsafe_inner_html(self):
        js_path = Path(settings.BASE_DIR) / 'static' / 'js' / 'pulse.js'
        js_source = js_path.read_text(encoding='utf-8')

        self.assertIn('textContent', js_source)
        self.assertNotIn('innerHTML', js_source)
        self.assertNotIn('outerHTML', js_source)
        self.assertNotIn('insertAdjacentHTML', js_source)
        self.assertNotIn('document.write', js_source)


class SeedDemoCommandTests(PulseTestMixin, TestCase):
    """Tests verifying `seed_demo` populates expected demo records idempotently."""

    def test_seed_demo_is_idempotent(self):
        call_command('seed_demo')
        self.assertEqual(User.objects.count(), 4)
        self.assertEqual(Profile.objects.count(), 4)
        self.assertEqual(Post.objects.count(), 6)
        self.assertEqual(Comment.objects.count(), 5)
        self.assertEqual(Like.objects.count(), 9)
        self.assertEqual(Follow.objects.count(), 7)

        for username in ('alex', 'maya', 'zoe', 'leo'):
            user = User.objects.get(username=username)
            self.assertTrue(user.check_password('PulseDemo123!'))
            self.assertTrue(bool(user.profile.avatar))

        # Running a second time must create zero duplicates.
        call_command('seed_demo')
        self.assertEqual(User.objects.count(), 4)
        self.assertEqual(Post.objects.count(), 6)
        self.assertEqual(Comment.objects.count(), 5)
        self.assertEqual(Like.objects.count(), 9)
        self.assertEqual(Follow.objects.count(), 7)


class DesignSystemAndAccessibilityAuditTests(PulseTestMixin, TestCase):
    """Regression checks for responsive CSS rules, reduced motion, SVG-only UI, and labels."""

    def test_pulse_css_tokens_responsive_and_a11y_rules_present(self):
        css_path = Path(settings.BASE_DIR) / 'static' / 'css' / 'pulse.css'
        css_text = css_path.read_text(encoding='utf-8')

        for expected in [
            '#EE5001',
            '#FCFFFF',
            '#C8FD03',
            '#111111',
            'overflow-x: clip',
            ':focus-visible',
            'cursor: pointer',
            'max-width: 1023px',
            'max-width: 767px',
            'prefers-reduced-motion: reduce',
        ]:
            self.assertIn(expected, css_text)

    def test_templates_use_svg_icons_no_emojis_and_explicit_labels(self):
        templates_dir = Path(settings.BASE_DIR) / 'templates'
        for html_file in templates_dir.rglob('*.html'):
            text = html_file.read_text(encoding='utf-8')
            # Guard against UI emoji characters (anything above U+2600).
            emojis = [ch for ch in text if ord(ch) > 0x2600]
            self.assertEqual(emojis, [], f'Unexpected emoji characters in {html_file}: {emojis}')

        # Verify key pages render CSRF meta tag, explicit labels, and SVG icons.
        user = User.objects.create_user(username='a11y_user', password='PulseStrong99!')
        self.client.login(username='a11y_user', password='PulseStrong99!')

        home_resp = self.client.get(reverse('home'))
        self.assertContains(home_resp, '<meta name="csrf-token"')
        self.assertContains(home_resp, '<label for="id_content"')
        self.assertContains(home_resp, '<label for="id_image"')
        self.assertContains(home_resp, '<svg')

        search_resp = self.client.get(reverse('search'))
        self.assertContains(search_resp, '<label for="id_q"')
