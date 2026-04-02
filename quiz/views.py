from urllib import request
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated
from common.utils.response import APIResponse
from email_service.tasks import send_brevo_report_task
from django.http import HttpResponse
from common.utils.hashids import decode_id
from quiz.models import UserQuizAttempt
from quiz.services.quiz_service import QuizService
from quiz.services.question_service import QuestionService
from quiz.services.attempt_service import AttemptService
from quiz.services.report.report_service import ReportService
from quiz.services.answer_service import AnswerService
from quiz.services.scoring_service import ScoringService
from quiz.services.archetype_service import ArchetypeService
from quiz.services.product.product_service import ProductService
from quiz.services.report.pdf_report_service import PDFReportService
from quiz.serializers import UserAnswerSerializer, AdminQuizAttemptSerializer
from quiz.services.insight_service import InsightService
from quiz.services.admin_service import AdminService    


from django.shortcuts import render




# QUIZ LIST + CREATE (ADMIN)
class QuizListCreateAPIView(APIView):

    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        return [IsAdminUser()]

    # LIST ACTIVE QUIZ
    def get(self, request):
        data, errors = QuizService.get_active_quiz()

        if errors:
            return APIResponse.not_found(errors)

        return APIResponse.success(
            message="Quiz fetched successfully",
            data=data
        )

    # CREATE QUIZ (ADMIN)
    def post(self, request):
        data, errors = QuizService.create_quiz(request.data)

        if errors:
            return APIResponse.validation_error(errors)

        return APIResponse.created(
            message="Quiz created successfully",
            data=data
        )


class QuizDetailAPIView(APIView):

    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        return [IsAdminUser()]

    # GET QUIZ
    def get(self, request, quiz_hash):
        quiz_id = decode_id(quiz_hash)
        if not quiz_id:
            return APIResponse.not_found("Invalid quiz id")

        data, errors = QuizService.get_active_quiz(quiz_id)

        if errors:
            return APIResponse.validation_error(errors)

        return APIResponse.success(
            message="Quiz fetched successfully",
            data=data
        )

    # UPDATE QUIZ
    def put(self, request, quiz_hash):
        quiz_id = decode_id(quiz_hash)
        if not quiz_id:
            return APIResponse.not_found("Invalid quiz id")

        data, errors = QuizService.update_quiz(
            quiz_id,
            request.data
        )

        if errors:
            return APIResponse.fail(
                message="Quiz update failed",
                errors=errors
            )

        return APIResponse.success(
            message="Quiz updated successfully",
            data=data
        )

    # DELETE QUIZ
    def delete(self, request, quiz_hash):
        quiz_id = decode_id(quiz_hash)
        if not quiz_id:
            return APIResponse.not_found("Invalid quiz id")

        success = QuizService.delete_quiz(quiz_id)
        if not success:
            return APIResponse.not_found("Quiz not found")

        return APIResponse.success(
            message="Quiz deleted successfully",
            data={}
        )

# QUESTION LIST + CREATE (ADMIN)
class QuestionListCreateAPIView(APIView):

    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        return [IsAdminUser()]

    # LIST QUESTIONS
    def get(self, request):

        quiz = QuizService.get_active_quiz_instance()
        if not quiz:
            return APIResponse.not_found("No active quiz")

        data, errors = QuestionService.list_questions()

        if errors:
            return APIResponse.validation_error(errors)

        return APIResponse.success(
            message="Questions fetched successfully",
            data=data
        )


    # CREATE QUESTION
    def post(self, request):
        data, errors = QuestionService.create_question(request.data)

        if errors:
            return APIResponse.validation_error(errors)

        return APIResponse.created(
            message="Question created successfully",
            data=data
        )
    

# UPDATE / DELETE – ADMIN
class QuestionDetailAPIView(APIView):

    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        return [IsAdminUser()]
    
        # ✅ GET SINGLE QUESTION (under quiz)
    def get(self, request, question_hash):
        question_id = decode_id(question_hash)
        if not question_id:
            return APIResponse.not_found("Invalid question id")

        data, errors = QuestionService.get_question(
            question_id
        )

        if errors:
            return APIResponse.validation_error(errors)

        return APIResponse.success(
            message="Question fetched successfully",
            data=data
        )
    
    
    # UPDATE QUESTION
    def put(self, request, question_hash):
        question_id = decode_id(question_hash)
        if not question_id:
            return APIResponse.not_found("Invalid question id")

        data, errors = QuestionService.update_question(
            question_id,
            request.data
        )

        if errors:
            return APIResponse.fail(
                message="Question update failed",
                errors=errors
            )

        return APIResponse.success(
            message="Question updated successfully",
            data=data
        )

    # DELETE QUESTION
    def delete(self, request, question_hash):
        question_id = decode_id(question_hash)
        if not question_id:
            return APIResponse.not_found("Invalid question id")

        success = QuestionService.delete_question(question_id)

        if not success:
            return APIResponse.not_found("Question not found")

        return APIResponse.success(
            message="Question deleted successfully",
            data={}
        )
    
# START QUIZ (CREATE ATTEMPT)
# class StartQuizAPIView(APIView):

#     permission_classes = [IsAuthenticated]

#     def post(self, request, quiz_hash):
#         quiz_id = decode_id(quiz_hash)
#         if not quiz_id:
#             return APIResponse.not_found("Invalid quiz id")

#         data, errors = AttemptService.start_attempt(
#             request.user,
#             quiz_id
#         )

#         if errors:
#             return APIResponse.fail(
#                 message="Failed to start quiz",
#                 errors=errors
#             )

#         return APIResponse.created(
#             message="Quiz started successfully",
#             data=data
#         )
from common.utils.hashids import encode_id
from datetime import timedelta


# SUBMIT QUIZ (ANSWERS + SCORE)
class SubmitQuizAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        quiz = QuizService.get_active_quiz_instance()
        if not quiz:
            return APIResponse.not_found("No active quiz")

        user = request.user
        profile = getattr(user, 'profile', None)

        if not user.first_name or not user.last_name or not profile or not profile.age or profile.annual_income is None:
            return APIResponse.validation_error(
                {"profile": "Please complete your profile (first name, last name, age, and annual income) before submitting the quiz."}
            )

        # Create attempt
        attempt, error = AttemptService.create_attempt_if_allowed(
            request.user
        )

        if error:
            return APIResponse.validation_error(error)

        # Save answers
        AnswerService.save_answers(attempt.id, request.data)

        # Scoring
        ScoringService.calculate(attempt.id)

        # Archetype
        ArchetypeService.assign_archetype(attempt)

        # Mark submitted (returns updated attempt)
        attempt = AttemptService.mark_submitted(attempt)

        # Automatically send report email
        from django.template.loader import render_to_string
        from django.templatetags.static import static
        import base64

        report, _ = ReportService.generate_report(request.user, attempt.id)
        if report:
            filename = f"Financial_Wellness_Report_{attempt.id}.pdf"
            pdf_buffer = PDFReportService.generate(report)
            
            subject = "Your Comprehensive Financial Wellness Analysis"
            text_content = (
                f"Hi {request.user.first_name or 'there'},\n\n"
                f"Please find your 20-page financial report attached.\n\n"
                f"from: reports@orcafinancial.com"
            )
            
            logo_url = request.build_absolute_uri(static('images/orcalogo.png'))
            html_content = render_to_string('report_email.html', {
                'user': request.user,
                'logo_url': logo_url
            })
            
            encoded_pdf = base64.b64encode(pdf_buffer.getvalue()).decode('utf-8')
            
            send_brevo_report_task.delay(
                to_email=request.user.email,
                subject=subject,
                text_content=text_content,
                attachment_content=encoded_pdf,
                attachment_name=filename,
                html_content=html_content
            )

        # Response
        response_data = {
            "attempt_id": encode_id(attempt.id),
            "completed_at": attempt.completed_at,
            "can_retake_now": False,
            "next_retake_allowed_after": attempt.next_retake_allowed_after,
            "days_until_retake": 180
        }

        return APIResponse.success(
            message="Quiz submitted successfully",
            data=response_data
        )


# QUIZ RESULT (USER)
class QuizResultAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, attempt_hash):
        attempt_id = decode_id(attempt_hash)
        
        if not attempt_id :
            return APIResponse.not_found("Invalid IDs")

        # Get the attempt object
        try:
            attempt = UserQuizAttempt.objects.get(pk=attempt_id, user=request.user)
        except UserQuizAttempt.DoesNotExist:
            return APIResponse.not_found("Attempt not found")

        # Calculate dimension-wise scores (0-10)
        ScoringService.calculate(attempt_id)

        # Assign levels (Beginner, Intermediate, Expert)
        ArchetypeService.assign_archetype(attempt)

        # Retrieve result including FinancialScoreComponents and insights
        data, errors = AttemptService.get_result(
            request.user, attempt.id
        )
        if errors:
            return APIResponse.validation_error(errors)
        
        # calculate score breakdown (already done above, but add to response)
        score = ScoringService.calculate(attempt_id)
        data["score_components"] = score

        return APIResponse.success(
            message="Financial wellness result fetched successfully",
            data=data
        )

class ArchetypeListCreateAPIView(APIView):
    permission_classes = [IsAdminUser]

    # LIST ALL ARCHETYPES
    def get(self, request, archetype_hash=None):
        # 1. Decode the hashid into a database integer ID
        # The decode_id utility returns None if the hash is invalid
        archetype_id = decode_id(archetype_hash) if archetype_hash else None

        # 2. Pass the decoded ID to your service layer
        # Your service should handle the logic for fetching one or all
        data = ArchetypeService.list_archetypes(archetype_id=archetype_id)

        return APIResponse.success(
            message="Archetypes fetched successfully",
            data=data
        )

    # CREATE ARCHETYPE
    def post(self, request, archetype_hash=None):
        # Decode the hash from the URL into an integer ID
        archetype_id = decode_id(archetype_hash) if archetype_hash else None
        
        # Pass the decoded ID or the validated data to your service
        data, errors = ArchetypeService.create_archetype(request.data)
        
        if errors:
            return APIResponse.validation_error(errors)

        return APIResponse.created(
            message="Archetype created successfully",
            data=data
        )


class ArchetypeDetailAPIView(APIView):
    permission_classes = [IsAdminUser]

    # UPDATE ARCHETYPE
    def put(self, request, archetype_id):
        # Convert the incoming hash string back to an integer PK
        decoded_pk = decode_id(archetype_id)
        
        if not decoded_pk:
            return APIResponse.validation_error({"id": "Invalid archetype hash"})

        data, errors = ArchetypeService.update_archetype(
            decoded_pk,
            request.data
        )

        if errors:
            return APIResponse.validation_error(errors)

        return APIResponse.success(
            message="Archetype updated successfully",
            data=data
        )

    # DELETE ARCHETYPE
    def delete(self, request, archetype_id):
        # Decode hash before service call
        decoded_pk = decode_id(archetype_id)
        
        success = ArchetypeService.delete_archetype(decoded_pk) if decoded_pk else False
        
        if not success:
            return APIResponse.not_found("Archetype not found")

        return APIResponse.success(
            message="Archetype deleted successfully",
            data={}
        )
    
class ArchetypeExpectationListAPIView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request, archetype_id):
        """List all expectations for a specific archetype"""
        decoded_archetype_id = decode_id(archetype_id)
        if not decoded_archetype_id:
            return APIResponse.validation_error({"archetype_id": "Invalid ID"})

        # Fetch using the service
        data = ArchetypeService.list_expectations(archetype_id=decoded_archetype_id)
        return APIResponse.success(
            message="Archetype expectations fetched successfully",
            data=data
        )

    def post(self, request, archetype_id):
        """Bulk create/update dimension expectations for an archetype"""
        decoded_archetype_id = decode_id(archetype_id)
        if not decoded_archetype_id:
            return APIResponse.validation_error({"archetype_id": "Invalid ID"})
        
        data, errors = ArchetypeService.save_expectations(decoded_archetype_id, request.data)
        if errors:
            return APIResponse.validation_error(errors)
            
        return APIResponse.created(message="Expectations saved successfully", data=data)

class ArchetypeExpectationDetailAPIView(APIView):
    permission_classes = [IsAdminUser]

    def put(self, request, expectation_id):
        """Update a specific expectation"""
        decoded_exp_id = decode_id(expectation_id)
        if not decoded_exp_id:
            return APIResponse.validation_error({"expectation_id": "Invalid ID"})

        data, errors = ArchetypeService.update_expectation(decoded_exp_id, request.data)
        if errors:
            return APIResponse.validation_error(errors)

        return APIResponse.success(message="Expectation updated", data=data)

    def delete(self, request, expectation_id):
        """Delete a specific expectation"""
        decoded_exp_id = decode_id(expectation_id)
        success = ArchetypeService.delete_expectation(decoded_exp_id)
        
        if not success:
            return APIResponse.not_found("Expectation not found")

        return APIResponse.success(message="Expectation deleted", data={})
    

class QuizReportAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request, attempt_hash):
        attempt_id = decode_id(attempt_hash)

        if not attempt_id:
            return APIResponse.not_found("Invalid attempt id")

        data, errors = ReportService.generate_report(
            user=request.user,
            attempt_id=attempt_id
        )

        if errors:
            return APIResponse.validation_error(errors)

        return APIResponse.success(
            message="Report generated successfully",
            data=data
        )
    

class ProductListCreateAPIView(APIView):

    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        return [IsAdminUser()]

    # LIST PRODUCTS
    def get(self, request):
        data = ProductService.list_products()
        return APIResponse.success(
            message="Products fetched successfully",
            data=data
        )

    # CREATE PRODUCT
    def post(self, request):
        data, errors = ProductService.create_product(request.data)
        if errors:
            return APIResponse.validation_error(errors)

        return APIResponse.created(
            message="Product created successfully",
            data=data
        )


class ProductDetailAPIView(APIView):
    permission_classes = [IsAdminUser]

    # UPDATE PRODUCT
    def put(self, request, product_hash):
        data, errors = ProductService.update_product(
            product_hash, request.data
        )
        if errors:
            return APIResponse.fail(
                message="Product update failed",
                errors=errors
            )

        return APIResponse.success(
            message="Product updated successfully",
            data=data
        )

    # DELETE PRODUCT
    def delete(self, request, product_hash):
        success = ProductService.delete_product(product_hash)
        if not success:
            return APIResponse.not_found("Product not found")

        return APIResponse.success(
            message="Product deleted successfully",
            data={}
        )
    

class DownloadFinancialReportView(APIView):
    permission_classes = [IsAuthenticated]
    """
    View to generate and download the Financial Wellness PDF report.
    """
    def get(self, request,attempt_hash):
        attempt_id = decode_id(attempt_hash)

        try:
            # 1. Fetch structured report data
            report_data, error = ReportService.generate_report(request.user, attempt_id)
            
            if error:
                return APIResponse.error("Report data could not be generated.")
            
            # 2. Generate PDF Buffer
            pdf_buffer = PDFReportService.generate(report_data)

            # Update download timestamp
            try:
                from django.utils import timezone
                from quiz.models import UserQuizAttempt
                attempt = UserQuizAttempt.objects.get(pk=attempt_id)
                attempt.report_downloaded_at = timezone.now()
                attempt.save(update_fields=['report_downloaded_at'])
            except Exception:
                pass

            # 3. Build HTTP Response
            filename = f"Financial_Report_{attempt_id}.pdf"
            response = HttpResponse(pdf_buffer.getvalue(), content_type='application/pdf')
            response['Content-Disposition'] = f'attachment; filename="{filename}.pdf"'
            response["Content-Length"] = len(pdf_buffer.getvalue())
            
            return response

        except Exception as e:
            return APIResponse.error(f"Error generating PDF: {str(e)}")


class SendReportEmailView(APIView):

    def post(self, request, attempt_hash):

        attempt_id = decode_id(attempt_hash)

        if not attempt_id:
            return APIResponse.not_found("Invalid attempt id")
        
        attempt = UserQuizAttempt.objects.filter(pk=attempt_id, user=request.user).first()
        if not attempt:
            return APIResponse.not_found("Attempt not found")

        report, errors = ReportService.generate_report(
            request.user,attempt_id
        )

        if not report:
            return APIResponse.error(
                errors.get("attempt", "Report not found")
            )

        filename = f"Financial_Wellness_Report_{attempt_id}.pdf"
        pdf_buffer = PDFReportService.generate(report)

        subject = "Your Comprehensive Financial Wellness Analysis"
        text_content = (
            f"Hi {request.user.first_name or 'there'},\n\n"
            f"Please find your 20-page financial report attached.\n\n"
            f"from: reports@orcafinancial.com"
        )

        from django.template.loader import render_to_string
        import os
        import base64
        from django.conf import settings
        from django.templatetags.static import static

        logo_url = request.build_absolute_uri(static('images/orcalogo.png'))

        html_content = render_to_string('report_email.html', {
            'user': request.user,
            'logo_url': logo_url
        })

        import base64
        # Encode bytes to base64 string for Celery JSON serialization
        encoded_pdf = base64.b64encode(pdf_buffer.getvalue()).decode('utf-8')

        # Dispatch the Celery task
        send_brevo_report_task.delay(
            to_email=request.user.email,
            subject=subject,
            text_content=text_content,
            attachment_content=encoded_pdf,
            attachment_name=filename,
            html_content=html_content
        )

        return APIResponse.success(
            message="Report email dispatched successfully!"
        )


# ADMIN VIEWS
class AdminQuizAttemptsListAPIView(APIView):
    """
    Admin-only endpoint to list all quiz attempts
    Supports filtering by user, quiz, and date range
    """
    permission_classes = [IsAdminUser]
    
    def get(self, request):
        from quiz.services.admin_service import AdminService
        
        data, count = AdminService.list_quiz_attempts(request.query_params)
        
        return APIResponse.success(
            message=f"Found {count} quiz attempts",
            data=data
        )


class AdminQuizAttemptDetailAPIView(APIView):
    """
    Admin-only endpoint to view detailed information about a specific quiz attempt
    """
    permission_classes = [IsAdminUser]
    
    def get(self, request, attempt_hash):
        
        data, error = AdminService.get_attempt_details(attempt_hash)
        
        if error:
            return APIResponse.not_found(error)
        
        return APIResponse.success(
            message="Attempt details fetched successfully",
            data=data
        )


class AdminUsersListAPIView(APIView):
    """
    Admin-only endpoint to list all registered users
    Supports filtering by active status, verification status, and search
    """
    permission_classes = [IsAdminUser]
    
    def get(self, request):
        
        data, count = AdminService.list_users(request.query_params)
        
        return APIResponse.success(
            message=f"Found {count} users",
            data=data
        )



