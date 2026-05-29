from rest_framework.test import APITestCase
from rest_framework import status
from api.models import User, Blog, Comment


class CommentListTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create(username='alice', email='alice@example.com')
        self.blog = Blog.objects.create(title='My Post', content='Hello', author=self.user)

    def test_create_comment(self):
        data = {'content': 'Great post!', 'author': self.user.id}
        response = self.client.post(f'/api/blogs/{self.blog.id}/comments/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Comment.objects.count(), 1)
        self.assertEqual(response.data['content'], 'Great post!')
        self.assertIn('id', response.data)
        self.assertIsNotNone(response.data['id'])
        self.assertIn('created_at', response.data)

    def test_list_comments_scoped_to_blog(self):
        other_blog = Blog.objects.create(title='Other', content='...', author=self.user)
        Comment.objects.create(content='C1', author=self.user, blog=self.blog)
        Comment.objects.create(content='C2', author=self.user, blog=self.blog)
        Comment.objects.create(content='C3', author=self.user, blog=other_blog)
        response = self.client.get(f'/api/blogs/{self.blog.id}/comments/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_create_comment_missing_content_returns_400(self):
        data = {'author': self.user.id}
        response = self.client.post(f'/api/blogs/{self.blog.id}/comments/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_comment_on_nonexistent_blog_returns_404(self):
        data = {'content': 'Hi', 'author': self.user.id}
        response = self.client.post('/api/blogs/999/comments/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


class CommentDetailTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create(username='alice', email='alice@example.com')
        self.blog = Blog.objects.create(title='My Post', content='Hello', author=self.user)
        self.comment = Comment.objects.create(content='Nice!', author=self.user, blog=self.blog)

    def test_get_comment(self):
        response = self.client.get(f'/api/comments/{self.comment.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['content'], 'Nice!')

    def test_get_nonexistent_comment_returns_404(self):
        response = self.client.get('/api/comments/999/')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_comment(self):
        data = {'content': 'Updated!', 'author': self.user.id}  # removed 'blog'
        response = self.client.put(f'/api/comments/{self.comment.id}/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['content'], 'Updated!')
        self.comment.refresh_from_db()
        self.assertEqual(self.comment.content, 'Updated!')
        self.assertEqual(self.comment.blog, self.blog)  # blog unchanged

    def test_delete_comment(self):
        response = self.client.delete(f'/api/comments/{self.comment.id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Comment.objects.count(), 0)
