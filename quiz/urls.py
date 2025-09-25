from django.urls import path
from . import views

urlpatterns = [
    # Authentication
    path('auth/register/', views.UserRegistrationView.as_view(), name='register'),
    path('auth/login/', views.login_view, name='login'),

    # Categories (Admin only)
    path('categories/', views.CategoryListCreateView.as_view(), name='category-list-create'),
    path('categories/<int:pk>/', views.CategoryRetrieveUpdateDestroyView.as_view(), name='category-detail'),

    # Quizzes
    path('quizzes/', views.QuizListCreateView.as_view(), name='quiz-list-create'),
    path('quizzes/<int:pk>/', views.QuizRetrieveUpdateDestroyView.as_view(), name='quiz-detail'),
    path('quizzes/<int:pk>/take/', views.QuizDetailView.as_view(), name='quiz-take'),

    # Questions (Admin only)
    path('quizzes/<int:quiz_id>/questions/', views.QuestionListCreateView.as_view(), name='question-list-create'),
    path('questions/<int:pk>/', views.QuestionRetrieveUpdateDestroyView.as_view(), name='question-detail'),

    # Submissions
    path('submit-quiz/', views.submit_quiz, name='submit-quiz'),
    path('my-submissions/', views.UserSubmissionHistoryView.as_view(), name='user-submissions'),
    path('all-submissions/', views.AllSubmissionsView.as_view(), name='all-submissions'),
    path('submissions/<int:pk>/', views.SubmissionDetailView.as_view(), name='submission-detail'),
]