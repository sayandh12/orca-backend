from quiz.models import QuizQuestion, FinancialQuiz
from quiz.serializers import QuizQuestionSerializer
from quiz.services.quiz_service import QuizService

class QuestionService:


    @staticmethod
    def list_questions():

        quiz = QuizService.get_active_quiz_instance()
        if not quiz:
            return None, {"quiz": "No active quiz found"}

        questions = QuizQuestion.objects.filter(
            quiz=quiz,
            is_active=True
        ).order_by("order")

        return QuizQuestionSerializer(questions, many=True).data, None

    @staticmethod
    def create_question_under_quiz(quiz_id, data):
        try:
            quiz = FinancialQuiz.objects.get(pk=quiz_id)
        except FinancialQuiz.DoesNotExist:
            return None, {"quiz_id": "Quiz not found"}

        serializer = QuizQuestionSerializer(data=data)
        if not serializer.is_valid():
            return None, serializer.errors

        question = serializer.save(quiz=quiz)
        return QuizQuestionSerializer(question).data, None

    @staticmethod
    def create_question(data):

        quiz = QuizService.get_active_quiz_instance()
        if not quiz:
            return None, {"quiz": "No active quiz found"}

        serializer = QuizQuestionSerializer(data=data)
        if not serializer.is_valid():
            return None, serializer.errors

        question = serializer.save(quiz=quiz)
        return QuizQuestionSerializer(question).data, None

    @staticmethod
    def delete_question(question_hash):
        try:
            QuizQuestion.objects.get(pk=question_hash).delete()
            return True
        except QuizQuestion.DoesNotExist:
            return False
        
    
    
    @staticmethod
    def get_question(question_id):
        try:
            question = QuizQuestion.objects.get(pk=question_id, is_active=True)
        except QuizQuestion.DoesNotExist:
            return None, {"question": "Question not found"}

        return QuizQuestionSerializer(question).data, None
    
    @staticmethod
    def update_question(question_id, data):
        try:
            question = QuizQuestion.objects.get(pk=question_id)
        except QuizQuestion.DoesNotExist:
            return None, {"question": "Question not found"}

        serializer = QuizQuestionSerializer(
            question,
            data=data,
            partial=True
        )

        if not serializer.is_valid():
            return None, serializer.errors

        question = serializer.save()
        return QuizQuestionSerializer(question).data, None

