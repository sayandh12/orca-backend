from django.db.models import Max
from quiz.models import UserQuizAttempt, FinancialScoreComponent, QuizQuestion

class ScoringService:
    @staticmethod
    def calculate(attempt_id):
        attempt = UserQuizAttempt.objects.get(pk=attempt_id)
        FinancialScoreComponent.objects.filter(attempt=attempt).delete()

        # 1. Map Questions to Dimensions and calculate max possible scores
        # This ensures we can normalize to a 0-10 scale
        questions = QuizQuestion.objects.filter(quiz=attempt.quiz)
        max_scores_per_dim = {}
        for q in questions:
            max_val = q.options.aggregate(Max('score_value'))['score_value__max'] or 0
            max_scores_per_dim[q.financial_dimension] = (
                max_scores_per_dim.get(q.financial_dimension, 0) + (max_val * q.weight)
            )

        # 2. Aggregate actual scores
        dimension_raw_totals = {}
        total_weighted_points = 0
        for ans in attempt.answers.select_related("question", "selected_option"):
            points = ans.selected_option.score_value * ans.question.weight
            total_weighted_points += points
            dim = ans.question.financial_dimension
            dimension_raw_totals[dim] = dimension_raw_totals.get(dim, 0) + points

        # 3. Store normalized scores (0-10 scale)
        for dim, raw_score in dimension_raw_totals.items():
            max_possible = max_scores_per_dim.get(dim, 1) # avoid div by zero
            normalized_score = (raw_score / max_possible) * 10 
            
            FinancialScoreComponent.objects.create(
                attempt=attempt,
                dimension=dim,
                score=round(normalized_score, 2)
            )

        # 4. Global 999 Score
        attempt.financial_score = min(int(total_weighted_points * 10), 999)
        attempt.save()
        return None