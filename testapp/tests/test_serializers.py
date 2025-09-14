from django.test import TestCase
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from testapp.models import Todo
from testapp.serializers import TodoSerializer


class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_todo_serializer_valid_data(self):
        data = {'title': 'Valid Todo', 'done': True}
        serializer = TodoSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        todo = serializer.save()
        self.assertEqual(todo.title, 'Valid Todo')
        self.assertTrue(todo.done)

    def test_todo_serializer_invalid_title(self):
        data = {'title': '', 'done': False}
        serializer = TodoSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('title', serializer.errors)

    def test_todo_serializer_whitespace_title(self):
        data = {'title': '   ', 'done': False}
        serializer = TodoSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('title', serializer.errors)

    def test_validate_title_valid(self):
        serializer = TodoSerializer()
        validated_title = serializer.validate_title("My Valid Title")
        self.assertEqual(validated_title, "My Valid Title")

    def test_validate_title_empty(self):
        serializer = TodoSerializer()
        with self.assertRaises(serializers.ValidationError) as context:
            serializer.validate_title("")
        self.assertEqual(str(context.exception), "['Title cannot be empty or whitespace-only.']")

    def test_validate_title_whitespace(self):
        serializer = TodoSerializer()
        with self.assertRaises(serializers.ValidationError) as context:
            serializer.validate_title("   ")
        self.assertEqual(str(context.exception), "['Title cannot be empty or whitespace-only.']")