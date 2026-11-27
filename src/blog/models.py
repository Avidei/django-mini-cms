import os
import uuid
from io import BytesIO

import reversion
from PIL import Image

from django.db import models
from django.conf import settings
from django.utils import timezone
from django.urls import reverse
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.db.models.signals import pre_save, post_delete
from django.dispatch import receiver

from django.core.exceptions import ValidationError
from django.db import models
from django.conf import settings
from django.dispatch import receiver
from django.urls import reverse
from django.utils import timezone

from taggit.managers import TaggableManager


# About site management models

class Header(models.Model):
    title = models.CharField(verbose_name="Logo", max_length=50)

    class Meta:
        verbose_name_plural = "Header"
        verbose_name = "Header"

    def __str__(self):
        return self.title

class Footer(models.Model):
    title = models.CharField(max_length=50)
    policy = models.CharField(max_length=100)
    copyright = models.CharField(max_length=100)

    class Meta:
        verbose_name_plural = "Footer"
        verbose_name = "Footer"

    def __str__(self):
        return self.title

# Posts

class PublishedManager(models.Manager) :
    def get_queryset(self):
        return (
            super().get_queryset().filter(status=Posts.Status.PUBLISHED)
        )


# ==============================
# Upload path
# ==============================

def post_image_path(instance, filename):
    slug = (instance.slug or "no-slug")[:20]  # limit to 20 chars
    return os.path.join(
        "posts",
        slug,
        f"{uuid.uuid4()}.webp"
    )


def thumbnail_path(instance, filename):
    return os.path.join(
        "posts",
        "thumbnails",
        f"{uuid.uuid4()}.webp"
    )


# ==============================
# Validators
# ==============================

def validate_image(image):
    if image.size > 5 * 1024 * 1024:
        raise ValidationError("Max file size is 5MB")


# ==============================
# Model
# ==============================
@reversion.register()
class Posts(models.Model):

    class Status(models.TextChoices):
        DRAFT = 'DF', 'Draft'
        PUBLISHED = 'PB', 'Published'

    objects = models.Manager()
    publishedmgr = PublishedManager()

    tags = TaggableManager()

    title = models.CharField(max_length=250)
    preview = models.TextField()
    body = models.TextField()
    slug = models.SlugField(max_length=250, unique=True)

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_DEFAULT,
        default=2,
        related_name='blog_posts'
    )

    published = models.DateTimeField(default=timezone.now)
    date_created = models.DateTimeField(auto_now_add=True)
    date_updated = models.DateTimeField(auto_now=True)

    image = models.ImageField(
        upload_to=post_image_path,
        blank=True,
        validators=[validate_image],
        default='defaults/default_post.webp',
        max_length=255
    )

    thumbnail = models.ImageField(
        upload_to=thumbnail_path,
        blank=True,
        max_length=255
    )

    status = models.CharField(
        max_length=2,
        choices=Status.choices,
        default=Status.DRAFT,
    )

    class Meta:
        ordering = ['-published']
        verbose_name_plural = "Posts"
        indexes = [
            models.Index(fields=['-published']),
        ]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('blog:post_detail', args=[
            self.published.year,
            self.published.month,
            self.published.day,
            self.slug,
        ])

    # ==============================
    # Image Processing
    # ==============================

    def process_image(self):
        img = Image.open(self.image)

        # Convert to RGB (important for PNG with alpha)
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")

        # Resize main image
        img.thumbnail((1024, 1024))

        # Save main image as WebP
        buffer = BytesIO()
        img.save(buffer, format="WEBP", quality=85, optimize=True)

        self.image = ContentFile(
            buffer.getvalue(),
            name=f"{uuid.uuid4()}.webp"
        )

        # Create thumbnail
        thumb = img.copy()
        thumb.thumbnail((1024, 1024))

        thumb_buffer = BytesIO()
        thumb.save(thumb_buffer, format="WEBP", quality=80, optimize=True)

        self.thumbnail = ContentFile(
            thumb_buffer.getvalue(),
            name=f"{uuid.uuid4()}.webp"
        )

    def save(self, *args, **kwargs):
        if self.image:
            if not self.pk:
                self.process_image()
            else:
                old = Posts.objects.filter(pk=self.pk).first()
                if old and old.image != self.image:
                    self.process_image()

        super().save(*args, **kwargs)


# ==============================
# Signals
# ==============================

@receiver(pre_save, sender=Posts)
def delete_old_files(sender, instance, **kwargs):
    if not instance.pk:
        return

    try:
        old = Posts.objects.get(pk=instance.pk)
    except Posts.DoesNotExist:
        return

    if old.image and old.image != instance.image:
        old.image.delete(False)

    if old.thumbnail and old.thumbnail != instance.thumbnail:
        old.thumbnail.delete(False)


@receiver(post_delete, sender=Posts)
def delete_files_on_delete(sender, instance, **kwargs):
    if instance.image:
        instance.image.delete(False)
    if instance.thumbnail:
        instance.thumbnail.delete(False)



class Comment(models.Model):
    post = models.ForeignKey(Posts, on_delete=models.CASCADE, related_name='comments')

    name = models.CharField(max_length=80)
    email = models.EmailField()
    body = models.TextField()
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-created']
        indexes = [
            models.Index(fields=['-created']),
        ]

    def __str__(self):
        return f'Comment by {self.name} on {self.post}'


