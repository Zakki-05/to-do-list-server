from django.db import models
from django.conf import settings

class Category(models.Model):
    name = models.CharField(max_length=100)
    color = models.CharField(max_length=7, default='#a855f7') # Hex color code
    icon = models.CharField(max_length=50, default='Folder') # Lucide Icon name

    class Meta:
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name

class Task(models.Model):
    PRIORITY_CHOICES = (
        ('high', 'High'),
        ('medium', 'Medium'),
        ('low', 'Low'),
    )
    STATUS_CHOICES = (
        ('todo', 'Todo'),
        ('in_progress', 'In Progress'),
        ('review', 'Review'),
        ('completed', 'Completed'),
    )

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='tasks')
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='todo')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, blank=True, null=True, related_name='tasks')
    tags = models.CharField(max_length=255, blank=True) # Comma-separated strings
    due_date = models.DateField(blank=True, null=True)
    completed = models.BooleanField(default=False)
    completion_percentage = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        # Auto-align completed boolean with status choices
        if self.status == 'completed':
            self.completed = True
            self.completion_percentage = 100
        else:
            self.completed = False
            if self.completion_percentage == 100:
                self.completion_percentage = 0
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title
