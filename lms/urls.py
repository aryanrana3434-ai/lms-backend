from django.urls import path,include
from rest_framework_simplejwt.views import TokenRefreshView
from .views import(RegisterView,LoginView,CourseCreateView,CourseDetailView,CourseListView,EnrollView,CourseProgressView,LessonCreateView,LessonCompleteView,InstructorDashboardView)
from .views import UserListView

urlpatterns=[
    
    path('auth/register/', RegisterView.as_view(), name='register'),
    path('auth/login/', LoginView.as_view(), name='token_obtain_pair'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('users/', UserListView.as_view(), name='user-list'),
    path('courses/', CourseListView.as_view(), name='course-list'),
    path('courses/create/', CourseCreateView.as_view(), name='course-create'),
    path('courses/<int:pk>/', CourseDetailView.as_view(), name='course-detail'),
    path('courses/<int:pk>/enroll/', EnrollView.as_view(), name='course-enroll'),
    path('courses/<int:pk>/progress/',CourseProgressView.as_view(), name='course-progress'),
    path('courses/<int:pk>/lessons/', LessonCreateView.as_view(), name='course-add-lesson'),

    path('lessons/<int:pk>/complete/', LessonCompleteView.as_view(), name='lesson-complete'),

    path('instructor/dashboard/', InstructorDashboardView.as_view(), name='instructor-dashboard'),
]
