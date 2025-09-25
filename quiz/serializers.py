from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User, Category, Quiz, Question, QuizSubmission, SubmissionAnswer

class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)
    confirm_password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'confirm_password', 'user_type', 'first_name', 'last_name']

    def validate(self, attrs):
        if attrs['password'] != attrs['confirm_password']:
            raise serializers.ValidationError("Passwords don't match")
        return attrs

    def create(self, validated_data):
        validated_data.pop('confirm_password')
        user = User.objects.create_user(**validated_data)
        return user

class UserLoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()

    def validate(self, attrs):
        username = attrs.get('username')
        password = attrs.get('password')

        if username and password:
            user = authenticate(username=username, password=password)
            if not user:
                raise serializers.ValidationError('Invalid credentials')
            if not user.is_active:
                raise serializers.ValidationError('User account is disabled')
            attrs['user'] = user
        return attrs

class CategorySerializer(serializers.ModelSerializer):
    quiz_count = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ['id', 'name', 'description', 'is_active', 'quiz_count', 'created_at']
        read_only_fields = ['created_by', 'created_at']

    def get_quiz_count(self, obj):
        return obj.quizzes.filter(is_active=True).count()

    def create(self, validated_data):
        validated_data['created_by'] = self.context['request'].user
        return super().create(validated_data)

class QuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Question
        fields = ['id', 'question_text', 'option_1', 'option_2', 'option_3', 'option_4', 'correct_option', 'is_active']

class QuestionCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Question
        fields = ['question_text', 'option_1', 'option_2', 'option_3', 'option_4', 'correct_option', 'is_active']

class QuizSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    questions_count = serializers.SerializerMethodField()

    class Meta:
        model = Quiz
        fields = ['id', 'title', 'description', 'category', 'category_name', 'is_active', 'time_limit', 'total_marks', 'questions_count', 'created_at']
        read_only_fields = ['created_by', 'total_marks', 'created_at']

    def get_questions_count(self, obj):
        return obj.questions.filter(is_active=True).count()

    def create(self, validated_data):
        validated_data['created_by'] = self.context['request'].user
        quiz = super().create(validated_data)
        quiz.calculate_total_marks()
        return quiz

class QuizDetailSerializer(serializers.ModelSerializer):
    questions = QuestionSerializer(many=True, read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)

    class Meta:
        model = Quiz
        fields = ['id', 'title', 'description', 'category_name', 'time_limit', 'total_marks', 'questions']

class QuizSubmissionCreateSerializer(serializers.Serializer):
    quiz_id = serializers.IntegerField()
    answers = serializers.ListField(
        child=serializers.DictField(
            child=serializers.IntegerField()
        )
    )

    def validate_quiz_id(self, value):
        try:
            quiz = Quiz.objects.get(id=value, is_active=True)
        except Quiz.DoesNotExist:
            raise serializers.ValidationError("Quiz not found or inactive")
        return value

    def validate_answers(self, value):
        for answer in value:
            if 'question_id' not in answer or 'selected_option' not in answer:
                raise serializers.ValidationError("Each answer must have question_id and selected_option")
            if answer['selected_option'] not in [1, 2, 3, 4]:
                raise serializers.ValidationError("Selected option must be between 1 and 4")
        return value

class QuizSubmissionSerializer(serializers.ModelSerializer):
    quiz_title = serializers.CharField(source='quiz.title', read_only=True)
    user_name = serializers.CharField(source='user.username', read_only=True)
    percentage = serializers.SerializerMethodField()

    class Meta:
        model = QuizSubmission
        fields = ['id', 'user_name', 'quiz_title', 'score', 'total_questions', 'percentage', 'submitted_at']

    def get_percentage(self, obj):
        if obj.total_questions > 0:
            return round((obj.score / obj.total_questions) * 100, 2)
        return 0

class SubmissionAnswerSerializer(serializers.ModelSerializer):
    question_text = serializers.CharField(source='question.question_text', read_only=True)
    correct_option = serializers.IntegerField(source='question.correct_option', read_only=True)

    class Meta:
        model = SubmissionAnswer
        fields = ['question_text', 'selected_option', 'correct_option', 'is_correct']