from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse

from .models import Post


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
