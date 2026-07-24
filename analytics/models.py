from django.db import models
from django.conf import settings

class Analytics(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='analytics')
    completed_tasks = models.IntegerField(default=0)
    pending_tasks = models.IntegerField(default=0)
    streak = models.IntegerField(default=0)
    productivity_score = models.IntegerField(default=0) # XP

    def __str__(self):
        return f"{self.user.email} Analytics"
