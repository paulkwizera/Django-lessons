from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse

from .models import Post, Tag


class PostWorkflowTests(TestCase):
    def setUp(self):
        self.author = User.objects.create_user(username="writer")

    def test_user_posts_page_shows_count_and_create_link(self):
        response = self.client.get(reverse("user_posts", args=[self.author.pk]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Posts by writer (0)")
        self.assertContains(
            response,
            reverse("post_create", args=[self.author.pk]),
        )

    def test_create_post_handles_get_invalid_and_valid_submissions(self):
        create_url = reverse("post_create", args=[self.author.pk])

        response = self.client.get(create_url)
        self.assertEqual(response.status_code, 200)

        response = self.client.post(create_url, {"title": "", "content": ""})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "This field is required.")

        response = self.client.post(
            create_url,
            {"title": "First post", "content": "Post body"},
        )
        post = Post.objects.get()
        self.assertEqual(response.status_code, 302)
        self.assertEqual(post.author, self.author)
        self.assertRedirects(response, reverse("post_detail", args=[post.pk]))

    def test_update_post_handles_get_and_invalid_submission(self):
        post = Post.objects.create(
            author=self.author,
            title="Original title",
            content="Original body",
        )
        update_url = reverse("post_update", args=[post.pk])

        response = self.client.get(update_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Original title")

        response = self.client.post(update_url, {"title": "", "content": ""})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "This field is required.")
        post.refresh_from_db()
        self.assertEqual(post.title, "Original title")

    def test_delete_post_confirmation_and_submission(self):
        post = Post.objects.create(
            author=self.author,
            title="To delete",
            content="Post body",
        )
        delete_url = reverse("post_delete", args=[post.pk])

        response = self.client.get(delete_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "To delete")

        response = self.client.post(delete_url)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(
            response,
            reverse("user_posts", args=[self.author.pk]),
        )
        self.assertFalse(Post.objects.filter(pk=post.pk).exists())


class TagWorkflowTests(TestCase):
    def setUp(self):
        self.author = User.objects.create_user(username="writer")
        self.django = Tag.objects.create(name="django")
        self.python = Tag.objects.create(name="python")

    def test_tag_list_shows_tags_with_post_counts(self):
        post = Post.objects.create(author=self.author, title="P", content="C")
        post.tags.add(self.django)

        response = self.client.get(reverse("tag_list"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "django")
        self.assertContains(response, "(1 posts)")
        self.assertContains(response, "(0 posts)")

    def test_create_tag_and_reject_duplicate(self):
        url = reverse("tag_create")

        response = self.client.post(url, {"name": "news"})
        self.assertRedirects(response, reverse("tag_list"))
        self.assertTrue(Tag.objects.filter(name="news").exists())

        response = self.client.post(url, {"name": "django"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "already exists")

    def test_create_post_saves_ticked_tags(self):
        # guards save_m2m(): without it the post is saved but the tags are lost
        url = reverse("post_create", args=[self.author.pk])

        self.client.post(
            url,
            {
                "title": "Tagged",
                "content": "Body",
                "tags": [self.django.pk, self.python.pk],
            },
        )

        post = Post.objects.get()
        self.assertEqual(set(post.tags.all()), {self.django, self.python})

    def test_update_post_changes_tags(self):
        post = Post.objects.create(author=self.author, title="P", content="C")
        post.tags.set([self.django, self.python])

        self.client.post(
            reverse("post_update", args=[post.pk]),
            {"title": "P", "content": "C", "tags": [self.python.pk]},
        )

        self.assertEqual(list(post.tags.all()), [self.python])

    def test_tag_detail_lists_posts_and_post_detail_lists_tags(self):
        post = Post.objects.create(author=self.author, title="Hello", content="C")
        post.tags.add(self.django)

        response = self.client.get(reverse("tag_detail", args=[self.django.pk]))
        self.assertContains(response, "Hello")
        self.assertContains(response, "by writer")

        response = self.client.get(reverse("post_detail", args=[post.pk]))
        self.assertContains(response, reverse("tag_detail", args=[self.django.pk]))

        other = self.client.get(reverse("tag_detail", args=[self.python.pk]))
        self.assertContains(other, "No posts use this tag yet.")

    def test_deleting_post_keeps_tags(self):
        post = Post.objects.create(author=self.author, title="P", content="C")
        post.tags.add(self.django)

        self.client.post(reverse("post_delete", args=[post.pk]))

        self.assertTrue(Tag.objects.filter(pk=self.django.pk).exists())
