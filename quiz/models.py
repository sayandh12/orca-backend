from django.conf import settings
from django.db import models
from django.utils import timezone



class FinancialQuiz(models.Model):
    """
    Represents a single financial assessment quiz
    (e.g. Financial Wellness Quiz 2026)
    """
    title = models.CharField(max_length=255)
    description = models.TextField()
    total_questions = models.PositiveIntegerField(default=25)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class QuizQuestion(models.Model):
    QUESTION_TYPE_CHOICES = (
        ('likert', 'Likert Scale'),
        ('yes_no', 'Yes / No'),
    )

    FINANCIAL_DIMENSION_CHOICES = (
    ('budgeting', 'Budgeting, cash flow & spending behaviour'),
    ('savings', 'Savings rate, emergency fund & resilience'),
    ('debt', 'Debt load & credit health'),
    ('protection', 'Protection, estate & preparedness, insurance'),
    ('investments', 'Investments, diversification & retirement readiness'),
    ('goals', 'Goals, planning & review'),
    ('risk', 'Risk attitude, money personality & behaviour'),
    ('literacy', 'Financial literacy, confidence & advice‐seeking'),
    ('stress', 'Stress, emotions & income resilience')
    )


    quiz = models.ForeignKey(FinancialQuiz,on_delete=models.CASCADE,related_name="questions")
    meta_title = models.CharField(max_length=200, blank=True, null=True)
    question_text = models.TextField()
    question_type = models.CharField(
        max_length=20,
        choices=QUESTION_TYPE_CHOICES
    )

    financial_dimension = models.CharField(
        max_length=20,
        choices=FINANCIAL_DIMENSION_CHOICES
    )
# Weight of this question in score calculation
    weight = models.IntegerField(default=1)
    order = models.PositiveIntegerField()
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.order}. {self.question_text[:50]}"


class QuestionOption(models.Model):
    question = models.ForeignKey(
        QuizQuestion,
        on_delete=models.CASCADE,
        related_name="options"
    )
    option_text = models.CharField(max_length=100)
    score_value = models.FloatField()
    order = models.PositiveIntegerField(default=1)

    def __str__(self):
        return self.option_text


class UserQuizAttempt(models.Model):
    """
    One complete quiz attempt by a user
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="financial_quiz_attempts"
    )

    quiz = models.ForeignKey(
        FinancialQuiz,
        on_delete=models.CASCADE
    )
    # Final score out of 999
    financial_score = models.PositiveIntegerField(default=0,)
        # Financial personality label
    archetype = models.CharField(max_length=100, blank=True)
    # Archetype explanation
    summary = models.TextField(blank=True)
    is_submitted = models.BooleanField(default=False)
    completed_at = models.DateTimeField(default=timezone.now,null=True, blank=True)
    started_at = models.DateTimeField(default=timezone.now)
    next_retake_allowed_after = models.DateTimeField(null=True, blank=True)
    report_downloaded_at = models.DateTimeField(null=True, blank=True)
    can_retake_quiz = models.BooleanField(default=True)

    @property
    def can_retake_now(self):
        """
        Calculates if the user can retake the quiz based on the 6 months (180 days) rule.
        """
        if not self.is_submitted or not self.next_retake_allowed_after:
            return True
        return timezone.now() >= self.next_retake_allowed_after

    def __str__(self):
        return f"{self.user} - {self.financial_score}"


class UserAnswer(models.Model):
    attempt = models.ForeignKey(
        UserQuizAttempt,
        on_delete=models.CASCADE,
        related_name="answers"
    )

    question = models.ForeignKey(
        QuizQuestion,
        on_delete=models.CASCADE
    )

    selected_option = models.ForeignKey(
        QuestionOption,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    def __str__(self):
        return f"Answer to {self.question.id}"



class FinancialScoreComponent(models.Model):
    """
    Stores category-wise score breakdown
    """

    attempt = models.ForeignKey(
        UserQuizAttempt,
        on_delete=models.CASCADE,
        related_name="score_components"
    )
    dimension = models.CharField(max_length=20)
    score = models.FloatField()

    #Store the level (Beginner, Intermediate, Expert)
    level = models.CharField(max_length=20, blank=True)
    
    def __str__(self):
        return f"{self.dimension}: {self.score}"


class FinancialArchetype(models.Model):
    
    name = models.CharField(max_length=100, unique=True)
    archetype_image = models.ImageField(upload_to='archetypes/', null=True, blank=True)
    description = models.TextField()
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

class ArchetypeDimensionExpectation(models.Model):
    archetype = models.ForeignKey(FinancialArchetype, on_delete=models.CASCADE, related_name="dimension_expectations")
    dimension = models.CharField(max_length=20, choices=QuizQuestion.FINANCIAL_DIMENSION_CHOICES)  # same choices as QuizQuestion.financial_dimension
    expected_score = models.FloatField()  # target score 0-100
    weight = models.FloatField(default=1.0)  # higher = more important in matching

    class Meta:
        unique_together = ['archetype', 'dimension']
        verbose_name = "Archetype Dimension Expectation"
        verbose_name_plural = "Archetype Dimension Expectations"

    def __str__(self):
        return f"{self.archetype.name} - {self.dimension} ({self.expected_score})"
    

class FinancialProduct(models.Model):
    CATEGORY_CHOICES = (
        ("insurance", "Insurance"),
        ("investment", "Investment"),
        ("saving", "Saving"),
        ("debt", "Debt"),
    )

    name = models.CharField(max_length=150)
    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES
    )

    # 👇 ONE of your 8 dimensions
    dimension = models.CharField(max_length=20)
    description = models.TextField()
    is_active = models.BooleanField(default=True)
    disclaimer = models.TextField(
        default="Illustrative suggestion. Not financial advice."
    )

    def __str__(self):
        return self.name
