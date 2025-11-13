from django.shortcuts import get_object_or_404
from django.db.models import Count, Avg
from django.contrib.auth import get_user_model

from rest_framework import generics, permissions, views, status
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import Course, Lesson, Enrollment, LessonCompletion
from .serializers import (
    UserRegisterSerializer,
    CourseListSerializer,
    CourseDetailSerializer,
    EnrollmentSerializer,
    LessonCompletionSerializer,
    LessonDetialSerializer,
    LessonCreateSerializer
    
    
)
from .permissions import IsInstructor, IsStudent, IsInstructorOrReadOnly

User = get_user_model()

class UserListView(generics.ListAPIView):
    queryset = User.objects.all()
    serializer_class = UserRegisterSerializer
    permission_classes = [permissions.IsAuthenticated]

class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserRegisterSerializer
    permission_classes = [AllowAny]


class LoginView(TokenObtainPairView):
    permission_classes = [AllowAny]



class CourseCreateView(generics.CreateAPIView):
    serializer_class = CourseListSerializer
    permission_classes = [permissions.IsAuthenticated, IsInstructor]

    def perform_create(self, serializer):
        serializer.save(instructor=self.request.user)


class CourseListView(generics.ListAPIView):
    serializer_class = CourseListSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return Course.objects.filter(
            deleted=False, state='published'
        ).select_related('instructor')

    filterset_fields = ['instructor__username', 'created_at']
    search_fields = ['title', 'description', 'instructor__username']


class CourseDetailView(generics.RetrieveAPIView):
    queryset = Course.objects.filter(deleted=False)
    serializer_class = CourseDetailSerializer
    permission_classes = [AllowAny]
    lookup_field = 'pk'



class EnrollView(views.APIView):
    permission_classes = [IsAuthenticated, IsStudent]

    def post(self, request, pk):
        course = get_object_or_404(
            Course, pk=pk, deleted=False, state='published'
        )
        if Enrollment.objects.filter(student=request.user, course=course).exists():
            return Response({'detail': 'Already enrolled.'}, status=status.HTTP_400_BAD_REQUEST)

        enrollment = Enrollment.objects.create(student=request.user, course=course)
        return Response(EnrollmentSerializer(enrollment).data, status=status.HTTP_201_CREATED)


class CourseProgressView(views.APIView):
    permission_classes = [IsAuthenticated, IsStudent]

    def get(self, request, pk):
        course = get_object_or_404(Course, pk=pk, deleted=False)
        enrollment = Enrollment.objects.filter(student=request.user, course=course).first()
        if not enrollment:
            return Response({"detail": "Not enrolled"}, status=status.HTTP_404_NOT_FOUND)

        enrollment.update_progress()
        return Response({
            "course_id": course.id,
            "progress_percent": enrollment.progress_percent
        })



class LessonCreateView(generics.CreateAPIView):
    serializer_class = LessonCreateSerializer
    permission_classes = [IsAuthenticated, IsInstructor]

    def perform_create(self, serializer):
        course = get_object_or_404(Course, pk=self.kwargs.get('pk'), deleted=False)
        if course.instructor != self.request.user:
            raise PermissionDenied("Only the course instructor can add lessons.")
        serializer.save(course=course)


class LessonCompleteView(views.APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, pk):
        user=request.user
        lesson = get_object_or_404(Lesson, pk=pk, deleted=False)
        course = lesson.course
        enrollment = Enrollment.objects.filter(student=user, course=course).first()
        if not enrollment:
            return Response({"detail": "Not enrolled in course"}, status=status.HTTP_400_BAD_REQUEST)

        # Mark this lesson as completed
        LessonCompletion.objects.update_or_create(
            student=user,
            lesson=lesson,
            defaults={"completed": True}
        )

        # Recalculate progress
        total_lessons = course.lessons.count()
        completed_lessons = LessonCompletion.objects.filter(
            student=user,
            lesson__course=course,
            completed=True
        ).count()

        progress = (completed_lessons / total_lessons) * 100 if total_lessons > 0 else 0
        enrollment.progress_percent = progress
        enrollment.save()

        return Response(
            {
                "message": f"Lesson '{lesson.title}' marked complete.",
                "progress_percent": progress
            },
            status=status.HTTP_200_OK
        )
        
class InstructorDashboardView(views.APIView):
    permission_classes = [IsAuthenticated, IsInstructor]

    def get(self, request):
        qs = (
            Course.objects.filter(instructor=request.user, deleted=False)
            .annotate(
                student_count=Count('enrollments'),
                avg_progress=Avg('enrollments__progress_percent')
            )
            .values('id', 'title', 'student_count', 'avg_progress')
        )
        return Response(list(qs))
