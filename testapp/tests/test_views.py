from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Todo
import json


class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)  # Authenticate for tests
        self.todo1 = Todo.objects.create(title="Initial Todo 1", done=False)
        self.todo2 = Todo.objects.create(title="Initial Todo 2", done=True)

    def test_todo_list_get(self):
        url = reverse('todo-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_todo_list_post_valid(self):
        url = reverse('todo-list')
        data = {'title': 'New Todo'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Todo.objects.count(), 3)
        self.assertEqual(Todo.objects.get(title='New Todo').title, 'New Todo')

    def test_todo_list_post_empty_title(self):
        url = reverse('todo-list')
        data = {'title': ''}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('title', response.data)
        self.assertEqual(Todo.objects.count(), 2)

    def test_todo_list_post_whitespace_title(self):
        url = reverse('todo-list')
        data = {'title': '   '}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('title', response.data)
        self.assertEqual(Todo.objects.count(), 2)

    def test_todo_detail_get_valid(self):
        url = reverse('todo-detail', kwargs={'pk': self.todo1.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], self.todo1.title)

    def test_todo_detail_get_invalid(self):
        url = reverse('todo-detail', kwargs={'pk': 999})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_todo_detail_put_valid(self):
        url = reverse('todo-detail', kwargs={'pk': self.todo1.pk})
        data = {'title': 'Updated Title', 'done': True}
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.todo1.refresh_from_db()
        self.assertEqual(self.todo1.title, 'Updated Title')
        self.assertTrue(self.todo1.done)

    def test_todo_detail_put_invalid(self):
        url = reverse('todo-detail', kwargs={'pk': self.todo1.pk})
        data = {'title': '', 'done': True}
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('title', response.data)

    def test_todo_detail_delete_valid(self):
        url = reverse('todo-detail', kwargs={'pk': self.todo1.pk})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Todo.objects.count(), 1)