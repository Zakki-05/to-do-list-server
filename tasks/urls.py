from django.urls import path
from .views import TaskViewSet, CategoryViewSet

urlpatterns = [
    # Categories
    path('categories/', CategoryViewSet.as_view({'get': 'list', 'post': 'create'}), name='category-list'),
    path('categories/<int:pk>/', CategoryViewSet.as_view({'get': 'retrieve', 'put': 'update', 'patch': 'partial_update', 'delete': 'destroy'}), name='category-detail'),

    # Tasks
    path('', TaskViewSet.as_view({'get': 'list', 'post': 'create'}), name='task-list'),
    path('<int:pk>/', TaskViewSet.as_view({'get': 'retrieve', 'put': 'update', 'patch': 'partial_update', 'delete': 'destroy'}), name='task-detail'),
    path('<int:pk>/complete/', TaskViewSet.as_view({'patch': 'complete'}), name='task-complete'),
]
