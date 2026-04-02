from quiz.models import UserQuizAttempt
from quiz.serializers import AdminQuizAttemptSerializer, UserAnswerSerializer
from quiz.services.insight_service import InsightService
from common.utils.hashids import decode_id


class AdminService:
    """
    Service for admin-related quiz operations
    """

    @staticmethod
    def list_quiz_attempts(query_params):
        """
        List all submitted quiz attempts with optional filtering
        """
        # Start with all submitted attempts
        attempts = UserQuizAttempt.objects.filter(
            is_submitted=True
        ).select_related('user', 'quiz').prefetch_related('score_components')
        
        # Filter by user (accepts user_id as encoded hash)
        user_hash = query_params.get('user')
        if user_hash:
            user_id = decode_id(user_hash)
            if user_id:
                attempts = attempts.filter(user_id=user_id)
        
        # Filter by quiz (accepts quiz_hash)
        # quiz_hash = query_params.get('quiz')
        # if quiz_hash:
        #     quiz_id = decode_id(quiz_hash)
        #     if quiz_id:
        #         attempts = attempts.filter(quiz_id=quiz_id)
        
        # Filter by date range
        start_date = query_params.get('start_date')
        end_date = query_params.get('end_date')
        
        if start_date:
            attempts = attempts.filter(completed_at__gte=start_date)
        if end_date:
            attempts = attempts.filter(completed_at__lte=end_date)
        
        # Order by most recent first
        attempts = attempts.order_by('-completed_at')
        
        # Serialize
        serializer = AdminQuizAttemptSerializer(attempts, many=True)
        
        return serializer.data, attempts.count()

    @staticmethod
    def get_attempt_details(attempt_hash):
        """
        Get detailed information about a specific quiz attempt
        """
        attempt_id = decode_id(attempt_hash)
        if not attempt_id:
            return None, "Invalid attempt ID"
        
        try:
            attempt = UserQuizAttempt.objects.select_related(
                'user', 'quiz'
            ).prefetch_related(
                'score_components', 'answers__question', 'answers__selected_option'
            ).get(pk=attempt_id)
        except UserQuizAttempt.DoesNotExist:
            return None, "Attempt not found"
        
        # Serialize basic attempt data
        serializer = AdminQuizAttemptSerializer(attempt)
        data = serializer.data
        
        # Add insights if submitted
        if attempt.is_submitted:
            insights = InsightService.generate(attempt.id)
            
            # Build score map
            score_map = {
                comp.dimension: comp.score
                for comp in attempt.score_components.all()
            }
            
            # Merge score into insights
            merged_insights = []
            for ins in insights:
                merged_insights.append({
                    "dimension": ins["dimension"],
                    "score": score_map.get(ins["dimension"], 0),
                    "message": ins["message"],
                })
            
            data['insights'] = merged_insights
        
        # Add user answers
        answers = attempt.answers.all()
        data['answers'] = UserAnswerSerializer(answers, many=True).data
        
        return data, None

    @staticmethod
    def list_users(query_params):
        """
        List all registered users with their profile information
        """
        from django.contrib.auth import get_user_model
        from common.utils.hashids import encode_id
        
        User = get_user_model()
        
        # Get all users
        users = User.objects.select_related('profile').all()
        
        # Filter by active status
        is_active = query_params.get('is_active')
        if is_active is not None:
            is_active_bool = is_active.lower() in ['true', '1', 'yes']
            users = users.filter(is_active=is_active_bool)
        
        # Filter by verification status
        verification_status = query_params.get('verification_status')
        if verification_status:
            users = users.filter(verification_status=verification_status)
        
        # Search by email or name
        search = query_params.get('search')
        if search:
            from django.db.models import Q
            users = users.filter(
                Q(email__icontains=search) |
                Q(first_name__icontains=search) |
                Q(last_name__icontains=search)
            )
        
        # Order by most recent first
        users = users.order_by('-date_joined')
        
        # Build user data
        user_list = []
        
        # Prefetch related data for efficiency
        from content.models import Certificate, UserModuleProgress, UserLessonProgress
        
        # Get all certificates, module counts, etc. for these users in bulk if possible
        # For simplicity and readability in this service, we'll do per-user lookups or subqueries
        # but in a high-traffic system, we'd use annotation.
        
        for user in users:
            profile = getattr(user, 'profile', None)
            
            # 1. Quiz Completion Status
            latest_attempt = user.financial_quiz_attempts.filter(is_submitted=True).order_by('-completed_at').first()
            
            # 2. Calculator Usage (from profile)
            calc_used = profile.calculator_used if profile else False
            
            # 3. Certificate Download
            cert = Certificate.objects.filter(user=user).first()
            has_cert = cert is not None
            cert_downloaded = cert.last_downloaded_at is not None if cert else False
            
            # 4. Module/Lesson Progress
            modules_completed = UserModuleProgress.objects.filter(user=user, completed=True).count()
            lessons_completed = UserLessonProgress.objects.filter(user=user, completed=True).count()
            
            # 5. Report Download (tracked on latest attempt)
            report_downloaded = latest_attempt.report_downloaded_at is not None if latest_attempt else False
            
            user_data = {
                'user_id': encode_id(user.id),
                'email': user.email,
                'phone_number': user.phone_number,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'full_name': f"{user.first_name} {user.last_name}".strip() or user.email or user.phone_number,
                'is_active': user.is_active,
                'is_staff': user.is_staff,
                'verification_status': user.verification_status,
                'date_joined': user.date_joined,
                
                # Progress Tracking Data
                'progress': {
                    'has_completed_quiz': latest_attempt is not None,
                    'calculator_used': calc_used,
                    'report_downloaded': report_downloaded,
                    'modules_completed': modules_completed,
                    'lessons_completed': lessons_completed,
                    'has_certificate': has_cert,
                    'certificate_downloaded': cert_downloaded,
                    'latest_quiz_score': latest_attempt.financial_score if latest_attempt else None,
                }
            }
            
            # Add profile information if exists
            if profile:
                user_data['profile'] = {
                    'age': profile.age,
                    'date_of_birth': profile.date_of_birth,
                    'gender': profile.gender,
                    'location': profile.location,
                    'annual_income': str(profile.annual_income) if profile.annual_income else None,
                    'employment_type': profile.employment_type,
                    'profile_image': profile.profile_image.url if profile.profile_image else None,
                    'profile_completion_step': profile.profile_completion_step,
                }
            else:
                user_data['profile'] = None
            
            user_list.append(user_data)
        
        return user_list, users.count()

    @staticmethod
    def get_user_details(user_hash):
        """
        Get comprehensive details for a single user
        """
        from django.contrib.auth import get_user_model
        from common.utils.hashids import decode_id, encode_id
        from content.models import Certificate, UserModuleProgress, UserLessonProgress
        
        User = get_user_model()
        user_id = decode_id(user_hash)
        
        if not user_id:
            return None, "Invalid user ID"
            
        try:
            user = User.objects.select_related('profile').get(pk=user_id)
        except User.DoesNotExist:
            return None, "User not found"
            
        profile = getattr(user, 'profile', None)
        latest_attempt = user.financial_quiz_attempts.filter(is_submitted=True).order_by('-completed_at').first()
        calc_used = profile.calculator_used if profile else False
        
        cert = Certificate.objects.filter(user=user).first()
        has_cert = cert is not None
        cert_downloaded = cert.last_downloaded_at is not None if cert else False
        
        modules_completed = UserModuleProgress.objects.filter(user=user, completed=True).count()
        lessons_completed = UserLessonProgress.objects.filter(user=user, completed=True).count()
        report_downloaded = latest_attempt.report_downloaded_at is not None if latest_attempt else False
        
        user_data = {
            'user_id': encode_id(user.id),
            'email': user.email,
            'phone_number': user.phone_number,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'full_name': f"{user.first_name} {user.last_name}".strip() or user.email or user.phone_number,
            'is_active': user.is_active,
            'is_staff': user.is_staff,
            'verification_status': user.verification_status,
            'date_joined': user.date_joined,
            'progress': {
                'has_completed_quiz': latest_attempt is not None,
                'calculator_used': calc_used,
                'report_downloaded': report_downloaded,
                'modules_completed': modules_completed,
                'lessons_completed': lessons_completed,
                'has_certificate': has_cert,
                'certificate_downloaded': cert_downloaded,
                'latest_quiz_score': latest_attempt.financial_score if latest_attempt else None,
                'latest_attempt_id': encode_id(latest_attempt.id) if latest_attempt else None,
            }
        }
        
        if profile:
            user_data['profile'] = {
                'age': profile.age,
                'date_of_birth': profile.date_of_birth,
                'gender': profile.gender,
                'location': profile.location,
                'annual_income': str(profile.annual_income) if profile.annual_income else None,
                'employment_type': profile.employment_type,
                'profile_image': profile.profile_image.url if profile.profile_image else None,
                'profile_completion_step': profile.profile_completion_step,
            }
        
        # Add KYC Documents
        from kyc.models import KYCDocument
        kyc_docs = KYCDocument.objects.filter(user=user)
        user_data['kyc_documents'] = [
            {
                'type': doc.document_type,
                'type_display': doc.get_document_type_display(),
                'number': doc.document_number,   
                'file_url': doc.document_file.url if doc.document_file else None,
                'uploaded_at': doc.created_at,
                'rejection_reason': doc.rejection_reason
            }
            for doc in kyc_docs
        ]
        
        return user_data, None
