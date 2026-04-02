from quiz.models import UserAnswer
from common.utils.hashids import decode_id


class AnswerService:

    @staticmethod
    def save_answers(attempt_id, payload):
        # remove previous answers (safe re-submit)
        UserAnswer.objects.filter(attempt_id=attempt_id).delete()

        for item in payload.get("answers", []):
            question_id = decode_id(item.get("question_id"))
            option_id = decode_id(item.get("selected_option_id"))

            if not question_id or not option_id:
                continue  # or raise validation error

            UserAnswer.objects.create(
                attempt_id=attempt_id,
                question_id=question_id,
                selected_option_id=option_id,
            )

        return None
