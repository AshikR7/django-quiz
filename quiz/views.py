from django.shortcuts import render

from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.db import transaction
from .models import User, Category, Quiz, Question, QuizSubmission, SubmissionAnswer
from .serializers import *
from .permissions import IsAdminUser, IsOwnerOrAdmin


# Authentication Views
class UserRegistrationView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def login_view(request):
    serializer = UserLoginSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.validated_data['user']
        refresh = RefreshToken.for_user(user)
        return Response({
            'refresh': str(refresh),
            'access': str(refresh.access_token),
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'user_type': user.user_type,
                'first_name': user.first_name,
                'last_name': user.last_name,
            }
        })
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# Category Views (Admin Only)
class CategoryListCreateView(generics.ListCreateAPIView):
    queryset = Category.objects.all().order_by('-created_at')
    serializer_class = CategorySerializer
    permission_classes = [IsAdminUser]


class CategoryRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAdminUser]


# Quiz Views
class QuizListCreateView(generics.ListCreateAPIView):
    serializer_class = QuizSerializer

    def get_queryset(self):
        if self.request.user.is_admin():
            return Quiz.objects.all().order_by('-created_at')
        return Quiz.objects.filter(is_active=True).order_by('-created_at')

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAdminUser()]
        return [permissions.IsAuthenticated()]


class QuizRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Quiz.objects.all()
    serializer_class = QuizSerializer

    def get_permissions(self):
        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            return [IsAdminUser()]
        return [permissions.IsAuthenticated()]


class QuizDetailView(generics.RetrieveAPIView):
    queryset = Quiz.objects.filter(is_active=True)
    serializer_class = QuizDetailSerializer
    permission_classes = [permissions.IsAuthenticated]


# Question Views (Admin Only)
class QuestionListCreateView(generics.ListCreateAPIView):
    serializer_class = QuestionCreateSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        quiz_id = self.kwargs['quiz_id']
        return Question.objects.filter(quiz_id=quiz_id).order_by('-created_at')

    def perform_create(self, serializer):
        quiz_id = self.kwargs['quiz_id']
        quiz = Quiz.objects.get(id=quiz_id)
        question = serializer.save(quiz=quiz)
        quiz.calculate_total_marks()


class QuestionRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Question.objects.all()
    serializer_class = QuestionCreateSerializer
    permission_classes = [IsAdminUser]

    def perform_update(self, serializer):
        question = serializer.save()
        question.quiz.calculate_total_marks()

    def perform_destroy(self, instance):
        quiz = instance.quiz
        instance.delete()
        quiz.calculate_total_marks()


# Quiz Submission Views
@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def submit_quiz(request):
    serializer = QuizSubmissionCreateSerializer(data=request.data)
    if serializer.is_valid():
        quiz_id = serializer.validated_data['quiz_id']
        answers = serializer.validated_data['answers']

        try:
            quiz = Quiz.objects.get(id=quiz_id, is_active=True)
        except Quiz.DoesNotExist:
            return Response({'error': 'Quiz not found'}, status=status.HTTP_404_NOT_FOUND)

        # Check if user has already submitted this quiz
        existing_submission = QuizSubmission.objects.filter(user=request.user, quiz=quiz).first()
        if existing_submission:
            return Response({'error': 'You have already submitted this quiz'}, status=status.HTTP_400_BAD_REQUEST)

        with transaction.atomic():
            # Create submission
            submission = QuizSubmission.objects.create(
                user=request.user,
                quiz=quiz,
                total_questions=quiz.questions.filter(is_active=True).count()
            )

            score = 0
            # Process each answer
            for answer_data in answers:
                try:
                    question = Question.objects.get(
                        id=answer_data['question_id'],
                        quiz=quiz,
                        is_active=True
                    )

                    selected_option = answer_data['selected_option']
                    is_correct = selected_option == question.correct_option

                    if is_correct:
                        score += 1

                    SubmissionAnswer.objects.create(
                        submission=submission,
                        question=question,
                        selected_option=selected_option,
                        is_correct=is_correct
                    )
                except Question.DoesNotExist:
                    continue

            # Update submission score
            submission.score = score
            submission.save()

            return Response({
                'message': 'Quiz submitted successfully',
                'score': score,
                'total_questions': submission.total_questions,
                'percentage': round((score / submission.total_questions) * 100,
                                    2) if submission.total_questions > 0 else 0
            })

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserSubmissionHistoryView(generics.ListAPIView):
    serializer_class = QuizSubmissionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return QuizSubmission.objects.filter(user=self.request.user).order_by('-submitted_at')


class AllSubmissionsView(generics.ListAPIView):
    queryset = QuizSubmission.objects.all().order_by('-submitted_at')
    serializer_class = QuizSubmissionSerializer
    permission_classes = [IsAdminUser]


class SubmissionDetailView(generics.RetrieveAPIView):
    queryset = QuizSubmission.objects.all()
    serializer_class = QuizSubmissionSerializer
    permission_classes = [IsOwnerOrAdmin]

    def retrieve(self, request, *args, **kwargs):
        submission = self.get_object()
        submission_data = self.get_serializer(submission).data

        # Get individual answers
        answers = SubmissionAnswer.objects.filter(submission=submission).select_related('question')
        answer_serializer = SubmissionAnswerSerializer(answers, many=True)

        submission_data['answers'] = answer_serializer.data
        return Response(submission_data)