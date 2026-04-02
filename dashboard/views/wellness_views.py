from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.contrib.auth import get_user_model
from quiz.models import UserQuizAttempt
from quiz.services.report.report_service import ReportService
from common.utils.hashids import encode_id, decode_id
from quiz.services.report.pdf_report_service import PDFReportService


User = get_user_model()

@login_required(login_url='dashboard:admin-login')
def wellness_score_list(request):
    """
    List all users with their latest wellness score.
    """
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, "You are not authorized to view this page.")
        return redirect('dashboard:index')

    query = request.GET.get('search', '')
    users = User.objects.all()

    if query:
        users = users.filter(
            Q(email__icontains=query) |
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query)
        )

    # Sort by recent activity or alphabetical
    users = users.order_by('-date_joined')

    # Get latest attempt for each user
    user_data = []
    for user in users:
        latest_attempt = UserQuizAttempt.objects.filter(
            user=user, 
            is_submitted=True
        ).order_by('-completed_at').first()
        
        display_name = user.get_full_name()
        if not display_name:
            display_name = user.email or user.phone_number or "Unknown User"

        user_data.append({
            'user': user,
            'latest_attempt': latest_attempt,
            'user_id_hash': encode_id(user.id),
            'display_name': display_name,
            'initials': (display_name[0] if display_name else "?").upper(),
            'profile_image': user.profile.profile_image.url if hasattr(user, 'profile') and user.profile.profile_image else None
        })

    paginator = Paginator(user_data, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'wellness/wellness_list.html', {
        'page_obj': page_obj,
        'search_query': query
    })

@login_required(login_url='dashboard:admin-login')
def wellness_report_detail(request, user_id):
    """
    View detailed wellness report for a specific user.
    """
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, "You are not authorized to view this page.")
        return redirect('dashboard:index')

    decoded_id = decode_id(user_id)
    if not decoded_id:
        messages.error(request, "Invalid User ID.")
        return redirect('dashboard:wellness_score_list')

    target_user = get_object_or_404(User, id=decoded_id)
    
    # Get latest submitted attempt
    latest_attempt = UserQuizAttempt.objects.filter(
        user=target_user, 
        is_submitted=True
    ).order_by('-completed_at').first()

    if not latest_attempt:
        messages.info(request, f"{target_user.get_full_name()} has not completed any wellness quiz yet.")
        return redirect('dashboard:wellness_score_list')

    # Use ReportService to get the comprehensive report data
    # Note: ReportService.generate_report usually expects user, quiz_id, attempt_id
    report_data, errors = ReportService.generate_report(
        user=target_user,
        # quiz_id=latest_attempt.quiz_id,
        attempt_id=latest_attempt.id
    )

    if errors:
        messages.error(request, "Error generating report data.")
        return redirect('dashboard:wellness_score_list')

    return render(request, 'wellness/wellness_detail.html', {
        'target_user': target_user,
        'report': report_data,
        'attempt': latest_attempt,
        'user_id_hash': user_id  # Pass hash for the PDF link
    })


@login_required(login_url='dashboard:admin-login')
def wellness_report_pdf(request, user_id):
    """
    Generate and download PDF report for a specific user using the standard service.
    """
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, "You are not authorized to view this page.")
        return redirect('dashboard:index')

    decoded_id = decode_id(user_id)
    if not decoded_id:
        messages.error(request, "Invalid User ID.")
        return redirect('dashboard:wellness_score_list')

    target_user = get_object_or_404(User, id=decoded_id)
    
    # Get latest submitted attempt
    latest_attempt = UserQuizAttempt.objects.filter(
        user=target_user, 
        is_submitted=True
    ).order_by('-completed_at').first()

    if not latest_attempt:
        messages.info(request, "No report available.")
        return redirect('dashboard:wellness_score_list')

    report_data, errors = ReportService.generate_report(
        user=target_user,
        # quiz_id=latest_attempt.quiz_id,
        attempt_id=latest_attempt.id
    )

    if errors:
        messages.error(request, "Error generating report data.")
        return redirect('dashboard:wellness_report_detail', user_id=user_id)

    # Use the shared PDF service to generate the exact same report
    try:
        pdf_buffer = PDFReportService.generate(report_data)
        pdf_buffer.seek(0)
    except Exception as e:
        messages.error(request, f"PDF generation failed: {str(e)}")
        return redirect('dashboard:wellness_report_detail', user_id=user_id)

    # Return as download or inline view
    from django.http import FileResponse
    
    filename = f"Wellness_Report_{target_user.first_name}_{target_user.last_name}_{latest_attempt.completed_at.strftime('%Y%m%d')}.pdf"
    
    response = FileResponse(pdf_buffer, content_type='application/pdf')
    
    if request.GET.get('view') == 'true':
        response['Content-Disposition'] = f'inline; filename="{filename}"'
    else:
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
    
    return response
