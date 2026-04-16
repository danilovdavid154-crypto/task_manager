import logging
from rest_framework import viewsets, generics, permissions
from rest_framework.filters import OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from .models import Task
from .serializers import TaskSerializer, UserSerializer
from django.contrib.auth.models import User
from django.contrib.auth.signals import user_logged_in
from django.dispatch import receiver

@receiver(user_logged_in)
def log_user_login(sender, request, user, **kwargs):
    logger.info(f"User logged in: {user.username}")

logger = logging.getLogger('tasks')

class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    permission_classes = (permissions.AllowAny,)
    serializer_class = UserSerializer

    def perform_create(self, serializer):
        user = serializer.save()
        logger.info(f"New user registered: {user.username}")

class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ['status']
    ordering_fields = ['created_at', 'priority']

    def get_queryset(self):
        # Оптимизация queryset: подтягиваем связанную модель owner одним запросом
        return Task.objects.filter(owner=self.request.user).select_related('owner')

    def perform_create(self, serializer):
        task = serializer.save(owner=self.request.user)
        logger.info(f"Task created: {task.title} by {self.request.user.username}")

    def perform_destroy(self, instance):
        logger.info(f"Task deleted: {instance.title} by {self.request.user.username}")
        instance.delete()