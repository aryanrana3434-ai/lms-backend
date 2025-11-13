# lms/serializers.py
from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Course, Lesson, Enrollment, LessonCompletion

User = get_user_model()

class UserRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    class Meta:
        model = User
        fields = ('id','username','email','password','first_name','last_name','role')

    def create(self, validated_data):
        pwd = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(pwd)
        user.save()
        return user


class LessonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = ('id','title','content','order','duration_minutes')

    def validate_duration_minutes(self, value):
        if value <= 0:
            raise serializers.ValidationError("duration_minutes must be positive")
        return value

    def validate(self, attrs):
        return attrs


class CourseListSerializer(serializers.ModelSerializer):
    instructor_name = serializers.CharField(source='instructor.username', read_only=True)
    class Meta:
        model = Course
        fields = ('id','title','description','instructor_name','state')


class CourseDetailSerializer(serializers.ModelSerializer):
    instructor_name = serializers.CharField(source='instructor.username', read_only=True)
    lessons = LessonSerializer(many=True, read_only=True)
    class Meta:
        model = Course
        fields = ('id','title','description','instructor_name','state','lessons')


class EnrollmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Enrollment
        fields = ('id','student','course','enrolled_at','progress_percent')
        read_only_fields = ('student','enrolled_at','progress_percent')


class LessonCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = ['id', 'title', 'content', 'course', 'order', 'duration_minutes']
        read_only_fields = ['id', 'course']

class LessonCompletionSerializer(serializers.ModelSerializer):
    class Meta:
        model = LessonCompletion
        fields = ('id','student','lesson','completed','completed_at')
        read_only_fields = ('student','lesson','completed_at')

class LessonDetialSerializer(serializers.ModelSerializer):
    course_title=serializers.CharField(source='course.title', read_only=True)
    class Meta:
        model=Lesson
        fields=['id','title','content','order','duration_minutes','course_title']