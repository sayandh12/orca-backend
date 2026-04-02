from quiz.models import FinancialQuiz
from quiz.serializers import FinancialQuizSerializer
from common.utils.hashids import decode_id
from django.db import IntegrityError


class QuizService:
    """
    Handles all quiz-level operations
    """

    @staticmethod
    def get_active_quiz():
        quiz = (
            FinancialQuiz.objects
            .filter(is_active=True)
            .order_by("-created_at")   # 👈 newest first
            .first()
        )

        if not quiz:
            return None, {"quiz": "No active quiz found"}

        return FinancialQuizSerializer(quiz).data, None
    
    # @staticmethod
    # def list_quizzes():
    #     quizzes = FinancialQuiz.objects.all().order_by("-created_at")
    #     return FinancialQuizSerializer(quizzes, many=True).data

    @staticmethod
    def get_active_quiz_instance():
        return (
            FinancialQuiz.objects
            .filter(is_active=True)
            .order_by("-created_at")
            .first()
        )


    # @staticmethod
    # def get_quiz_detail(quiz_hash):
    #     quiz_id = decode_id(quiz_hash)
    #     if not quiz_id:
    #         return None, {"quiz": "Invalid quiz id"}

    #     try:
    #         quiz = FinancialQuiz.objects.get(pk=quiz_id)
    #     except FinancialQuiz.DoesNotExist:
    #         return None, {"quiz": "Quiz not found"}

    #     return FinancialQuizSerializer(quiz).data, None

    @staticmethod
    def create_quiz(data):
        try:
            quiz = FinancialQuiz.objects.create(
                title=data.get("title"),
                description=data.get("description"),
                total_questions=data.get("total_questions", 25),
                is_active=data.get("is_active", True),
            )
            return FinancialQuizSerializer(quiz).data, None

        except IntegrityError:
            return None, {"quiz": "Failed to create quiz"}

    @staticmethod
    def update_quiz(quiz_id, data, partial=False):
        try:
            quiz = FinancialQuiz.objects.get(pk=quiz_id)
        except FinancialQuiz.DoesNotExist:
            return None, {"quiz": "Quiz not found"}

        for field in ["title", "description", "total_questions", "is_active"]:
            if field in data:
                setattr(quiz, field, data[field])

        quiz.save()
        return FinancialQuizSerializer(quiz).data, None

    @staticmethod
    def delete_quiz(quiz_id):
        deleted, _ = FinancialQuiz.objects.filter(pk=quiz_id).delete()
        return deleted > 0
