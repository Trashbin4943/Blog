from django.db import IntegrityError
from django.test import TestCase
from api.models import User, Blog, Comment


class UserModelTest(TestCase):
    def test_create_user(self):
        user = User.objects.create(username='alice', email='alice@example.com')
        self.assertEqual(user.username, 'alice')
        self.assertEqual(user.email, 'alice@example.com')
        self.assertIsNotNone(user.created_at)

    def test_username_is_unique(self):
        User.objects.create(username='alice', email='alice@example.com')
        with self.assertRaises(IntegrityError):
            User.objects.create(username='alice', email='other@example.com')


class BlogModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create(username='alice', email='alice@example.com')

    def test_create_blog(self):
        blog = Blog.objects.create(title='Hello', content='World', author=self.user)
        self.assertEqual(blog.title, 'Hello')
        self.assertEqual(blog.author, self.user)
        self.assertIsNotNone(blog.created_at)
        self.assertIsNotNone(blog.updated_at)

    def test_delete_user_cascades_to_blog(self):
        Blog.objects.create(title='Hello', content='World', author=self.user)
        self.user.delete()
        self.assertEqual(Blog.objects.count(), 0)


class CommentModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create(username='alice', email='alice@example.com')
        self.blog = Blog.objects.create(title='Hello', content='World', author=self.user)

    def test_create_comment(self):
        comment = Comment.objects.create(content='Nice!', author=self.user, blog=self.blog)
        self.assertEqual(comment.content, 'Nice!')
        self.assertEqual(comment.author, self.user)
        self.assertEqual(comment.blog, self.blog)

    def test_delete_blog_cascades_to_comment(self):
        Comment.objects.create(content='Nice!', author=self.user, blog=self.blog)
        self.blog.delete()
        self.assertEqual(Comment.objects.count(), 0)

    def test_delete_user_cascades_to_comment(self):
        Comment.objects.create(content='Nice!', author=self.user, blog=self.blog)
        self.user.delete()
        self.assertEqual(Comment.objects.count(), 0)
