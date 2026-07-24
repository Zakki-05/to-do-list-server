from rest_framework import serializers
from .models import Analytics

class AnalyticsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Analytics
        fields = ('id', 'completed_tasks', 'pending_tasks', 'streak', 'productivity_score')
