from rest_framework import viewsets, permissions, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Task, Category
from .serializers import TaskSerializer, CategorySerializer
from django_filters.rest_framework import DjangoFilterBackend

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAuthenticated]

    # Prepopulate default categories for convenience on first get if empty
    def list(self, request, *args, **kwargs):
        if not Category.objects.exists():
            Category.objects.bulk_create([
                Category(name='Work', color='#a855f7', icon='Briefcase'),
                Category(name='Personal', color='#06b6d4', icon='Heart'),
                Category(name='Urgent', color='#ec4899', icon='Flame'),
                Category(name='Habits', color='#10b981', icon='Zap')
            ])
        return super().list(request, *args, **kwargs)

class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    
    # Configure filtering, searching and ordering parameters
    filterset_fields = ['status', 'priority', 'completed', 'category']
    search_fields = ['title', 'description', 'tags']
    ordering_fields = ['due_date', 'created_at', 'priority']
    ordering = ['-created_at']

    def get_queryset(self):
        # Security isolation: Users can only see and edit their own tasks
        return Task.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        task = serializer.save(user=self.request.user)
        
        # Grant user XP on task creation
        self.update_user_xp(25) # +25 XP
        
        # Trigger an automatic milestone check
        from notifications.models import Notification
        Notification.objects.create(
            user=self.request.user,
            title="Task Scheduled",
            message=f'Task "{task.title}" has been successfully added.'
        )

    def perform_destroy(self, instance):
        title = instance.title
        instance.delete()
        # Log notification
        from notifications.models import Notification
        Notification.objects.create(
            user=self.request.user,
            title="Task Removed",
            message=f'Task "{title}" has been removed from your archive.'
        )

    @action(detail=True, methods=['patch'], url_path='complete')
    def complete(self, request, pk=None):
        task = self.get_object()
        task.completed = not task.completed
        if task.completed:
            task.status = 'completed'
            task.completion_percentage = 100
            xp_granted = 100
            message = f'Task "{task.title}" resolved! +100 XP gained.'
        else:
            task.status = 'todo'
            task.completion_percentage = 0
            xp_granted = -100
            message = f'Task "{task.title}" marked unresolved.'
            
        task.save()
        
        # Update user analytics score
        self.update_user_xp(xp_granted, task.completed)

        return Response({
            "status": "success",
            "completed": task.completed,
            "message": message
        }, status=status.HTTP_200_OK)

    def update_user_xp(self, amount, is_complete=False):
        from analytics.models import Analytics
        analytics, created = Analytics.objects.get_or_create(user=self.request.user)
        analytics.productivity_score = max(0, analytics.productivity_score + amount)
        
        # Increment completed count inside analytics on completions
        if is_complete and amount > 0:
            analytics.completed_tasks += 1
            if analytics.pending_tasks > 0:
                analytics.pending_tasks -= 1
        elif not is_complete and amount < 0:
            analytics.completed_tasks = max(0, analytics.completed_tasks - 1)
            analytics.pending_tasks += 1
        
        analytics.save()
