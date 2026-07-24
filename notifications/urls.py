from django.urls import path
from .views import NotificationViewSet

urlpatterns = [
    path('', NotificationViewSet.as_view({'get': 'list'}), name='notification-list'),
    path('<int:pk>/read/', NotificationViewSet.as_view({'patch': 'mark_read'}), name='notification-read'),
    path('clear/', NotificationViewSet.as_view({'post': 'clear_all'}), name='notification-clear'),
]
