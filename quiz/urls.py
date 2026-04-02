from django.urls import path
from .views import (
    QuizListCreateAPIView,
    QuizDetailAPIView,
    QuestionListCreateAPIView,
    QuestionDetailAPIView,
    # StartQuizAPIView,
    SubmitQuizAPIView,
    QuizResultAPIView,
    ArchetypeListCreateAPIView,
    ArchetypeDetailAPIView,
    ArchetypeExpectationListAPIView,
    ArchetypeExpectationDetailAPIView,
    QuizReportAPIView,
    ProductListCreateAPIView,
    ProductDetailAPIView,
    DownloadFinancialReportView,
    SendReportEmailView,
    AdminQuizAttemptsListAPIView,
    AdminQuizAttemptDetailAPIView,
    AdminUsersListAPIView,
)

urlpatterns = [

    # LIST all quizzes (GET)
    # CREATE quiz (POST – admin)
    path("quizzes/",QuizListCreateAPIView.as_view(),name="quiz-list-create"),

    # RETRIEVE / UPDATE / DELETE quiz
    path("quizzes/<str:quiz_hash>/",QuizDetailAPIView.as_view(),name="quiz-detail"),

    # START quiz (create attempt)
    # path("quizzes/start/<str:quiz_hash>/",StartQuizAPIView.as_view(),name="quiz-start"),


    path("archetypes/",ArchetypeListCreateAPIView.as_view(),name="archetype-list-create"),
    path("archetypes/<str:archetype_id>/",ArchetypeDetailAPIView.as_view(),name="archetype-detail"),

    # Create and List all expectations for a specific archetype
    path("archetypes/<str:archetype_id>/expectations/", ArchetypeExpectationListAPIView.as_view(), name="archetype-expectation-list"),

    # Update and Delete view for a specific expectation
    path("archetypes/expectations/<str:expectation_id>/", ArchetypeExpectationDetailAPIView.as_view(), name="archetype-expectation-detail"),


    # CREATE question under quiz (admin)
    path("questions/",QuestionListCreateAPIView.as_view(),name="question-list-by-quiz"),

    # RETRIEVE / UPDATE / DELETE question
    path("questions/<str:question_hash>/",QuestionDetailAPIView.as_view(),name="question-detail"),

    # SUBMIT quiz answers
    path("submit/",SubmitQuizAPIView.as_view(),name="quiz-submit"),

    # GET quiz result
    path("attempts/<str:attempt_hash>/result/",QuizResultAPIView.as_view(),name="quiz-result"),

    path("attempts/<str:attempt_hash>/report/",QuizReportAPIView.as_view(),name="quiz-report"),
    # PRODUCTS
    path("products/", ProductListCreateAPIView.as_view(),name="product-list-create"),
    path("products/<str:product_hash>/",ProductDetailAPIView.as_view(),name="product-detail"),

    path("download-report/<str:attempt_hash>/", DownloadFinancialReportView.as_view(), name="download-financial-report"),
    path("send-report-email/<str:attempt_hash>/", SendReportEmailView.as_view(), name="send-report-email"),

    # ADMIN ENDPOINTS
    path("admin/attempts/", AdminQuizAttemptsListAPIView.as_view(), name="admin-quiz-attempts-list"),
    path("admin/attempts/<str:attempt_hash>/", AdminQuizAttemptDetailAPIView.as_view(), name="admin-quiz-attempt-detail"),
    path("admin/users/", AdminUsersListAPIView.as_view(), name="admin-users-list"),

]
