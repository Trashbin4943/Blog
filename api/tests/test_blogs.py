from rest_framework.test import APITestCase
from rest_framework import status
from api.models import User, Blog


class BlogListTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create(username='alice', email='alice@example.com')

    def test_create_blog(self):
        data = {'title': 'My Post', 'content': 'Hello world', 'author': self.user.id}
        response = self.client.post('/api/blogs/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Blog.objects.count(), 1)
        self.assertEqual(response.data['title'], 'My Post')
        self.assertIn('id', response.data)
        self.assertIn('created_at', response.data)
        self.assertIn('updated_at', response.data)

    def test_list_blogs(self):
        Blog.objects.create(title='Post 1', content='...', author=self.user)
        Blog.objects.create(title='Post 2', content='...', author=self.user)
        response = self.client.get('/api/blogs/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_create_blog_missing_title_returns_400(self):
        data = {'content': 'Hello', 'author': self.user.id}
        response = self.client.post('/api/blogs/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class BlogDetailTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create(username='alice', email='alice@example.com')
        self.blog = Blog.objects.create(title='My Post', content='Hello', author=self.user)

    def test_get_blog(self):
        response = self.client.get(f'/api/blogs/{self.blog.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], 'My Post')

    def test_get_nonexistent_blog_returns_404(self):
        response = self.client.get('/api/blogs/999/')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_blog(self):
        data = {'title': 'Updated', 'content': 'New content', 'author': self.user.id}
        response = self.client.put(f'/api/blogs/{self.blog.id}/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], 'Updated')
        self.blog.refresh_from_db()
        self.assertEqual(self.blog.title, 'Updated')
        self.assertEqual(self.blog.content, 'New content')

    def test_update_changes_updated_at(self):
        import time
        time.sleep(0.01)  # ensure timestamps differ
        original_updated_at = self.blog.updated_at
        data = {'title': 'Changed', 'content': 'Changed content', 'author': self.user.id}
        response = self.client.put(f'/api/blogs/{self.blog.id}/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.blog.refresh_from_db()
        self.assertGreater(self.blog.updated_at, original_updated_at)

    def test_delete_blog(self):
        response = self.client.delete(f'/api/blogs/{self.blog.id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Blog.objects.count(), 0)
