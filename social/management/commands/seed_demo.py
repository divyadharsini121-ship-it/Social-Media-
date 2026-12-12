"""Management command to populate idempotent demo data for Pulse."""

from io import BytesIO

from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from PIL import Image, ImageDraw

from social.models import Comment, Follow, Like, Post, Profile

DEMO_PASSWORD = 'PulseDemo123!'


def _make_avatar_bytes(bg_color, accent_color, ring_color):
    """Generate a vibrant 256x256 PNG avatar image using Pillow."""
    size = 256
    img = Image.new('RGB', (size, size), bg_color)
    draw = ImageDraw.Draw(img)

    # Diagonal kinetic highlight band
    draw.polygon([(0, 190), (256, 70), (256, 130), (0, 250)], fill=accent_color)
    # Center emblem rings
    draw.ellipse([52, 52, 204, 204], fill=ring_color)
    draw.ellipse([86, 86, 170, 170], fill=bg_color)
    draw.ellipse([110, 110, 146, 146], fill=accent_color)

    buffer = BytesIO()
    img.save(buffer, format='PNG')
    return buffer.getvalue()


def _make_post_image_bytes(bg_color, stripe_color, orb_color):
    """Generate an 800x500 PNG graphic placeholder for demo posts."""
    width, height = 800, 500
    img = Image.new('RGB', (width, height), bg_color)
    draw = ImageDraw.Draw(img)

    # Kinetic diagonal speed streaks
    for offset in (-80, 40, 160, 280):
        draw.polygon(
            [
                (offset, height),
                (offset + 220, 0),
                (offset + 275, 0),
                (offset + 55, height),
            ],
            fill=stripe_color,
        )

    # Bold geometric circles for focal contrast
    draw.ellipse([480, 90, 720, 330], fill=orb_color)
    draw.ellipse([540, 150, 660, 270], fill=bg_color)
    draw.rounded_rectangle([70, 340, 350, 410], radius=35, fill='#FCFFFF')

    buffer = BytesIO()
    img.save(buffer, format='PNG')
    return buffer.getvalue()


class Command(BaseCommand):
    """Populate the database with sample users, posts, comments, likes, and follows."""

    help = 'Seed idempotent demo users, avatars, posts, comments, likes, and follows for Pulse.'

    def handle(self, *args, **options):
        users_spec = [
            {
                'username': 'alex',
                'first_name': 'Alex',
                'last_name': 'Rivera',
                'email': 'alex@pulse.demo',
                'bio': 'Creative director & kinetic design enthusiast. Building in bright orange and acid lime.',
                'avatar_colors': ('#EE5001', '#C8FD03', '#111111'),
            },
            {
                'username': 'maya',
                'first_name': 'Maya',
                'last_name': 'Chen',
                'email': 'maya@pulse.demo',
                'bio': 'Frontend craftsperson, runner, and coffee nerd. Sharing daily UI & city snapshots.',
                'avatar_colors': ('#111111', '#C8FD03', '#EE5001'),
            },
            {
                'username': 'zoe',
                'first_name': 'Zoe',
                'last_name': 'Patel',
                'email': 'zoe@pulse.demo',
                'bio': 'Sound designer & street photographer capturing movement after dark.',
                'avatar_colors': ('#1D4ED8', '#C8FD03', '#FCFFFF'),
            },
            {
                'username': 'leo',
                'first_name': 'Leo',
                'last_name': 'Morales',
                'email': 'leo@pulse.demo',
                'bio': 'Indie maker shipping small web experiments and weekend cycling routes.',
                'avatar_colors': ('#0F766E', '#EE5001', '#C8FD03'),
            },
        ]

        users = {}
        created_users = 0

        for spec in users_spec:
            user, was_created = User.objects.get_or_create(
                username=spec['username'],
                defaults={
                    'first_name': spec['first_name'],
                    'last_name': spec['last_name'],
                    'email': spec['email'],
                },
            )
            if was_created:
                created_users += 1
            if was_created or not user.check_password(DEMO_PASSWORD):
                user.set_password(DEMO_PASSWORD)
                user.save()

            profile, _ = Profile.objects.get_or_create(user=user)
            updated_profile = False
            if not profile.bio:
                profile.bio = spec['bio']
                updated_profile = True
            if not profile.avatar:
                avatar_bytes = _make_avatar_bytes(*spec['avatar_colors'])
                profile.avatar.save(
                    f"{spec['username']}_avatar.png",
                    ContentFile(avatar_bytes),
                    save=False,
                )
                updated_profile = True
            if updated_profile:
                profile.save()

            users[spec['username']] = user

        posts_spec = [
            {
                'key': 'alex_launch',
                'author': 'alex',
                'content': (
                    'Morning sprint on the new Pulse visual identity: bold tangerine energy '
                    'paired with calm, distraction-free reading cards. What do you think of the contrast?'
                ),
                'image_colors': ('#EE5001', '#FF722B', '#C8FD03'),
            },
            {
                'key': 'maya_run',
                'author': 'maya',
                'content': (
                    '6:15 AM waterfront 8K before opening the laptop. Fresh air always unlocks '
                    'the cleanest CSS architecture.'
                ),
                'image_colors': ('#111111', '#27272A', '#C8FD03'),
            },
            {
                'key': 'zoe_synth',
                'author': 'zoe',
                'content': (
                    'Layering field recordings from the subway station with analog pads tonight. '
                    'Motion has a rhythm when you slow down to listen.'
                ),
                'image_colors': ('#1E3A8A', '#2563EB', '#EE5001'),
            },
            {
                'key': 'leo_notes',
                'author': 'leo',
                'content': (
                    'Shipped a tiny SQLite backup script in 40 lines of Python today. '
                    'Simple tools you actually understand beat over-engineered stacks every time.'
                ),
                'image_colors': None,
            },
            {
                'key': 'maya_espresso',
                'author': 'maya',
                'content': (
                    'Dialed in a washed Ethiopian pour-over at the corner roastery. '
                    'Bright citrus notes and zero meetings until noon.'
                ),
                'image_colors': ('#7C2D12', '#EE5001', '#C8FD03'),
            },
            {
                'key': 'alex_weekend',
                'author': 'alex',
                'content': (
                    'Reminder to step away from screens for a bit this evening and sketch on paper. '
                    'Best layout ideas rarely start inside a grid.'
                ),
                'image_colors': None,
            },
        ]

        posts = {}
        created_posts = 0

        for idx, spec in enumerate(posts_spec, start=1):
            author = users[spec['author']]
            post, was_created = Post.objects.get_or_create(
                author=author,
                content=spec['content'],
            )
            if was_created:
                created_posts += 1
            if spec['image_colors'] and not post.image:
                img_bytes = _make_post_image_bytes(*spec['image_colors'])
                post.image.save(
                    f"demo_post_{idx}_{spec['key']}.png",
                    ContentFile(img_bytes),
                    save=True,
                )
            posts[spec['key']] = post

        comments_spec = [
            ('alex_launch', 'maya', 'The acid lime highlights pop nicely against the white cards.'),
            ('alex_launch', 'zoe', 'Super legible and energetic without feeling noisy.'),
            ('maya_run', 'alex', 'Sunrise miles are undefeated. Great pace!'),
            ('zoe_synth', 'leo', 'Would love to hear a snippet once you bounce the mix.'),
            ('leo_notes', 'maya', 'Amen to boring, reliable tooling.'),
        ]

        created_comments = 0
        for post_key, author_name, body in comments_spec:
            _, was_created = Comment.objects.get_or_create(
                post=posts[post_key],
                author=users[author_name],
                body=body,
            )
            if was_created:
                created_comments += 1

        likes_spec = [
            ('maya', 'alex_launch'),
            ('zoe', 'alex_launch'),
            ('leo', 'alex_launch'),
            ('alex', 'maya_run'),
            ('zoe', 'maya_run'),
            ('alex', 'zoe_synth'),
            ('maya', 'zoe_synth'),
            ('maya', 'leo_notes'),
            ('alex', 'maya_espresso'),
        ]

        created_likes = 0
        for username, post_key in likes_spec:
            _, was_created = Like.objects.get_or_create(
                user=users[username],
                post=posts[post_key],
            )
            if was_created:
                created_likes += 1

        follows_spec = [
            ('alex', 'maya'),
            ('alex', 'zoe'),
            ('maya', 'alex'),
            ('maya', 'zoe'),
            ('zoe', 'alex'),
            ('zoe', 'leo'),
            ('leo', 'maya'),
        ]

        created_follows = 0
        for follower_name, following_name in follows_spec:
            _, was_created = Follow.objects.get_or_create(
                follower=users[follower_name],
                following=users[following_name],
            )
            if was_created:
                created_follows += 1

        self.stdout.write(
            self.style.SUCCESS(
                'Pulse demo seed complete: '
                f'{created_users} new users, '
                f'{created_posts} new posts, '
                f'{created_comments} new comments, '
                f'{created_likes} new likes, '
                f'{created_follows} new follows '
                f'(demo password: {DEMO_PASSWORD}).'
            )
        )
