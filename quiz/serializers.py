from rest_framework import serializers
from common.utils.hashids import encode_id, decode_id
from django.utils import timezone
from datetime import timedelta
from quiz.models import (
    FinancialQuiz,
    QuizQuestion,
    QuestionOption,
    UserQuizAttempt,
    UserAnswer,
    FinancialScoreComponent,
    FinancialArchetype,
    ArchetypeDimensionExpectation,
    FinancialProduct
)


class QuestionOptionSerializer(serializers.ModelSerializer):
    id = serializers.SerializerMethodField()

    class Meta:
        model = QuestionOption
        fields = (
            "id",
            "option_text",
            "order",
            "score_value",
        )

    def get_id(self, obj):
        return encode_id(obj.id)


class QuizQuestionSerializer(serializers.ModelSerializer):
    id = serializers.SerializerMethodField()
    options = QuestionOptionSerializer(many=True, required=False)

    financial_dimension = serializers.ChoiceField(
        choices=QuizQuestion.FINANCIAL_DIMENSION_CHOICES,
        write_only=True
    )
    dimension = serializers.CharField(
        source="get_financial_dimension_display",
        read_only=True
    )

    class Meta:
        model = QuizQuestion
        fields = (
            "id",
            "meta_title", 
            "question_text",
            "question_type",
            "weight",
            "financial_dimension", 
            "dimension",
            "order",
            "options",
        )

    def get_id(self, obj):
        return encode_id(obj.id)
    def create(self, validated_data):
        options_data = validated_data.pop("options", [])
        question = QuizQuestion.objects.create(**validated_data)

        for option in options_data:
            QuestionOption.objects.create(
                question=question,
                **option
            )

        return question


class FinancialQuizSerializer(serializers.ModelSerializer):
    id = serializers.SerializerMethodField()

    class Meta:
        model = FinancialQuiz
        fields = (
            "id",
            "title",
            "description",
            "total_questions",
        )

    def get_id(self, obj):
        return encode_id(obj.id)


class SubmitAnswerSerializer(serializers.Serializer):
    question_id = serializers.CharField()
    selected_option_id = serializers.CharField()

    def validate(self, data):
        question_id = decode_id(data["question_id"])
        option_id = decode_id(data["selected_option_id"])

        if not question_id:
            raise serializers.ValidationError(
                {"question_id": "Invalid question id"}
            )

        if not option_id:
            raise serializers.ValidationError(
                {"selected_option_id": "Invalid option id"}
            )

        # Replace encoded IDs with decoded IDs
        data["question_id"] = question_id
        data["selected_option_id"] = option_id
        return data

class UserAnswerSerializer(serializers.ModelSerializer):
    question_id = serializers.SerializerMethodField()
    selected_option_id = serializers.SerializerMethodField()
    question_text = serializers.CharField(
        source="question.question_text",
        read_only=True
    )
    selected_option_text = serializers.CharField(
        source="selected_option.option_text",
        read_only=True
    )

    class Meta:
        model = UserAnswer
        fields = (
            "question_id",
            "question_text",
            "selected_option_id",
            "selected_option_text",
        )

    def get_question_id(self, obj):
        return encode_id(obj.question_id)

    def get_selected_option_id(self, obj):
        return encode_id(obj.selected_option_id)

class FinancialScoreComponentSerializer(serializers.ModelSerializer):
    class Meta:
        model = FinancialScoreComponent
        fields = (
            "dimension",
            "score",
            "level",
        )

class QuizResultSerializer(serializers.ModelSerializer):
    attempt_id = serializers.SerializerMethodField()
    score_components = FinancialScoreComponentSerializer(
        many=True,
        read_only=True
    )
    can_retake_now = serializers.SerializerMethodField()
    next_retake_allowed_after = serializers.SerializerMethodField()
    days_until_retake = serializers.SerializerMethodField()

    completed_at = serializers.DateTimeField(read_only=True)
    score_label = serializers.SerializerMethodField()

    class Meta:
        model = UserQuizAttempt
        fields = (
            "attempt_id",
            "completed_at",
            "financial_score",
            "score_label",
            "archetype",
            "summary",
            "score_components",
            "can_retake_now",
            "next_retake_allowed_after",
            "days_until_retake"
        )

    def get_attempt_id(self, obj):
        return encode_id(obj.id)

    def get_score_label(self, obj):
        score = obj.financial_score
        if score >= 800:
            return "Strong"
        elif score >= 600:
            return "Developing"
        elif score >= 400:
            return "Vulnerable"
        elif score >= 200:
            return "At Risk"
        else:
            return "Critical"

    def get_can_retake_now(self, obj):
        """True if user can start a new attempt right now"""
        return obj.can_retake_now

    def get_next_retake_allowed_after(self, obj):
        """Earliest datetime when next attempt is allowed"""
        if obj.completed_at:
            return obj.completed_at + timedelta(days=180)
        return None

    def get_days_until_retake(self, obj):
        """Number of full days until retake is allowed (0 if already allowed)"""
        next_allowed = self.get_next_retake_allowed_after(obj)
        if not next_allowed:
            return 0

        delta = next_allowed - timezone.now()
        if delta.total_seconds() <= 0:
            return 0
        return delta.days + 1


class UserQuizAttemptSerializer(serializers.ModelSerializer):
    id = serializers.SerializerMethodField()
    # quiz_id = serializers.SerializerMethodField()

    class Meta:
        model = UserQuizAttempt
        fields = (
            "id",
            # "quiz_id",
            "financial_score",
            "is_submitted",
            "started_at"
        )
        read_only_fields = (
            "financial_score",
            "started_at",
            "is_submitted",
        )

    def get_id(self, obj):
        return encode_id(obj.id)

    # def get_quiz_id(self, obj):
    #     return encode_id(obj.quiz_id)


    

class ArchetypeSerializer(serializers.ModelSerializer):
    # Matches the key used in ArchetypeService.list_archetypes/create_archetype
    archetype_id = serializers.SerializerMethodField()
    
    class Meta:
        model = FinancialArchetype
        fields = (
            "archetype_id",
            "name",
            "archetype_image",
            "description",
        )

    def get_archetype_id(self, obj):
        # Always encode the internal database 'id' for the API response
        return encode_id(obj.id)
    
class ArchetypeDimensionExpectationSerializer(serializers.ModelSerializer):
    # Unique HashID for this specific expectation entry
    expectation_id = serializers.SerializerMethodField()
    # HashID for the parent archetype
    archetype_id = serializers.SerializerMethodField()

    class Meta:
        model = ArchetypeDimensionExpectation 
        fields = (
            "expectation_id",
            "archetype_id",
            "dimension",
            "expected_score",
            "weight",
        )

    def get_expectation_id(self, obj):
        return encode_id(obj.id)

    def get_archetype_id(self, obj):
        return encode_id(obj.archetype_id)
    
class FinancialProductSerializer(serializers.ModelSerializer):
    id = serializers.SerializerMethodField()

    class Meta:
        model = FinancialProduct
        fields = (
            "id",
            "name",
            "category",
            "dimension",
            "description",
            "is_active",
            "disclaimer",
        )

    def get_id(self, obj):
        return encode_id(obj.id)


# Admin Serializers
class AdminQuizAttemptSerializer(serializers.ModelSerializer):
    """
    Serializer for admin to view all quiz attempts with user details
    """
    attempt_id = serializers.SerializerMethodField()
    # quiz_id = serializers.SerializerMethodField()
    quiz_title = serializers.CharField(source='quiz.title', read_only=True)
    
    # User information
    user_id = serializers.SerializerMethodField()
    username = serializers.CharField(source='user.email', read_only=True)
    user_email = serializers.EmailField(source='user.email', read_only=True)
    user_full_name = serializers.SerializerMethodField()
    
    # Score components
    score_components = FinancialScoreComponentSerializer(many=True, read_only=True)
    score_label = serializers.SerializerMethodField()
    
    class Meta:
        model = UserQuizAttempt
        fields = (
            'attempt_id',
            # 'quiz_id',
            'quiz_title',
            'user_id',
            'username',
            'user_email',
            'user_full_name',
            'financial_score',
            'score_label',
            'archetype',
            'summary',
            'is_submitted',
            'started_at',
            'completed_at',
            'score_components',
        )
    
    def get_attempt_id(self, obj):
        return encode_id(obj.id)
    
    # def get_quiz_id(self, obj):
    #     return encode_id(obj.quiz_id)
    
    def get_user_id(self, obj):
        return encode_id(obj.user_id)
    
    def get_user_full_name(self, obj):
        if obj.user.first_name or obj.user.last_name:
            return f"{obj.user.first_name} {obj.user.last_name}".strip()
        return obj.user.email

    def get_score_label(self, obj):
        score = obj.financial_score
        if score >= 800:
            return "Strong"
        elif score >= 600:
            return "Developing"
        elif score >= 400:
            return "Vulnerable"
        elif score >= 200:
            return "At Risk"
        else:
            return "Critical"
