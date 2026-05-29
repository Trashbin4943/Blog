from rest_framework.test import APITestCase
from rest_framework import status
from api.models import User


class UserListTests(APITestCase):
    def test_create_user(self):
        data = {'username': 'alice', 'email': 'alice@example.com'}
        response = self.client.post('/api/users/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(User.objects.count(), 1)
        self.assertEqual(response.data['username'], 'alice')
        self.assertIn('id', response.data)
        self.assertIsNotNone(response.data['id'])
        self.assertIn('created_at', response.data)

    def test_list_users(self):
        User.objects.create(username='alice', email='alice@example.com')
        User.objects.create(username='bob', email='bob@example.com')
        response = self.client.get('/api/users/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_create_user_missing_username_returns_400(self):
        response = self.client.post('/api/users/', {'email': 'alice@example.com'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class UserDetailTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create(username='alice', email='alice@example.com')

    def test_get_user(self):
        response = self.client.get(f'/api/users/{self.user.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['username'], 'alice')

    def test_get_nonexistent_user_returns_404(self):
        response = self.client.get('/api/users/999/')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_user(self):
        data = {'username': 'alice_updated', 'email': 'new@example.com'}
        response = self.client.put(f'/api/users/{self.user.id}/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['username'], 'alice_updated')
        self.user.refresh_from_db()
        self.assertEqual(self.user.username, 'alice_updated')

    def test_delete_user(self):
        response = self.client.delete(f'/api/users/{self.user.id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(User.objects.count(), 0)
