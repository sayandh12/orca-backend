from quiz.models import UserQuizAttempt,FinancialQuiz
from quiz.serializers import UserQuizAttemptSerializer,QuizResultSerializer
from quiz.services.insight_service import InsightService
from django.utils import timezone
from datetime import timedelta


class AttemptService:

    @staticmethod
    def create_attempt_if_allowed(user):
        """
        Creates a new attempt only if:
        - No previous submitted attempt exists OR
        - Last submitted attempt is older than 6 months
        """
        quiz = FinancialQuiz.objects.filter(is_active=True).order_by("-created_at").first()
        if not quiz:
            return None, {"quiz": "No active quiz found"}

        last_attempt = UserQuizAttempt.objects.filter(
            user=user,
            quiz=quiz,
            is_submitted=True
        ).order_by('-completed_at').first()

        if last_attempt and not last_attempt.can_retake_now:
            retake_allowed_after = last_attempt.next_retake_allowed_after
            
            days_remaining = 0
            if retake_allowed_after:
                delta = retake_allowed_after - timezone.now()
                days_remaining = max(0, delta.days + 1)

            return None, {
                "error": "retake_restricted",
                "last_completed": last_attempt.completed_at,
                "next_available": retake_allowed_after,
                "days_remaining": days_remaining
            }

        # Create fresh attempt
        attempt = UserQuizAttempt.objects.create(
            user=user,
            quiz=quiz
        )

        return attempt, None

    @staticmethod
    def mark_submitted(attempt):
        """
        Marks attempt as submitted and updates retake date
        """

        attempt.is_submitted = True
        attempt.completed_at = timezone.now()
        attempt.next_retake_allowed_after = attempt.completed_at + timedelta(days=180)

        attempt.save(update_fields=[
            "is_submitted",
            "completed_at",
            "next_retake_allowed_after"
        ])

        return attempt

    @staticmethod
    def get_result(user, attempt_id):
        """
        Returns result only if:
        - Attempt exists
        - Belongs to user
        - Belongs to quiz
        - Is submitted
        """

        try:
            attempt = UserQuizAttempt.objects.select_related("quiz").get(
                pk=attempt_id,
                user=user,
                is_submitted=True
            )
        except UserQuizAttempt.DoesNotExist:
            return None, {"attempt": "Submitted attempt not found"}

        # Base serialized data
        result = QuizResultSerializer(attempt).data

        # Dimension score map
        score_map = {
            comp.dimension: comp.score
            for comp in attempt.score_components.all()
        }

        # Generate insights
        insights = InsightService.generate(attempt.id)

        # Merge insights with scores
        merged_insights = [
            {
                "dimension": ins["dimension"],
                "score": score_map.get(ins["dimension"], 0),
                "message": ins["message"],
            }
            for ins in insights
        ]

        result["insights"] = merged_insights

        from quiz.services.report.report_service import ReportService
        components = attempt.score_components.all()
        result["recommendations"] = ReportService._generate_recommendations(components)

        return result, None
