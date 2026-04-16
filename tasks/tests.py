from rest_framework.test import APITestCase
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Task
from rest_framework import status

class TaskAPITestCase(APITestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(username='user1', password='password123')
        self.user2 = User.objects.create_user(username='user2', password='password123')
        
        # Получаем JWT токен для user1
        response = self.client.post(reverse('token_obtain_pair'), {'username': 'user1', 'password': 'password123'})
        self.token1 = response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + self.token1)

    def test_registration(self):
        response = self.client.post(reverse('register'), {'username': 'newuser', 'password': 'newpassword123'})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_create_task(self):
        data = {'title': 'My test task', 'priority': 'high'}
        response = self.client.post('/api/tasks/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Task.objects.count(), 1)

    def test_list_and_isolation(self):
        # Создаем задачи от разных пользователей
        Task.objects.create(title="Task 1", owner=self.user1)
        Task.objects.create(title="Task 2", owner=self.user2)

        # user1 должен видеть только Task 1
        response = self.client.get('/api/tasks/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['title'], "Task 1")
        
    def test_login(self):
        # Тестируем получение JWT токена
        response = self.client.post(reverse('token_obtain_pair'), {'username': 'user1', 'password': 'password123'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)

    def test_update_task(self):
        task = Task.objects.create(title="Old Title", owner=self.user1)
        response = self.client.patch(f'/api/tasks/{task.id}/', {'title': 'New Title'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        task.refresh_from_db()
        self.assertEqual(task.title, 'New Title')

    def test_delete_task(self):
        task = Task.objects.create(title="To be deleted", owner=self.user1)
        response = self.client.delete(f'/api/tasks/{task.id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Task.objects.count(), 0)