from django.shortcuts import render, redirect
from django.db.models import Sum, Count
from decimal import Decimal
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
from dashboard.forms import AdminProfileForm

from dashboard.decorators import superadmin_required
from accounts.models import CustomUser as User
from quiz.models import FinancialProduct as Product, UserQuizAttempt
from enquiry.models import Enquiry

def landing(request):
    """Root URL view - redirects to dashboard if admin is logged in, otherwise to admin login."""
    # If user is authenticated and is staff/superuser, redirect to dashboard
    if request.user.is_authenticated and (request.user.is_staff or request.user.is_superuser):
        return redirect('dashboard:index')
    
    # If user is not authenticated or not admin, redirect to admin login
    return redirect('dashboard:admin_login')

def admin_login(request):
    """Admin login page view."""
    return render(request, 'admin_login.html')

def admin_forgot_password(request):
    """Admin forgot password page view."""
    return render(request, 'forgot_password.html')

@superadmin_required
def index(request):
    """Dashboard index view - requires superadmin authentication."""
    from django.utils import timezone
    from datetime import datetime, timedelta
    import json
    
    # Calculate dashboard metrics
    total_customers = User.objects.filter(is_staff=False).count()
    
    # Quiz statistics
    # total_quiz_attempts = UserQuizAttempt.objects.filter(is_submitted=True).count()
    total_quiz_submitted = UserQuizAttempt.objects.filter(is_submitted=True).count()
    
    # Enquiry statistics
    total_enquiries = Enquiry.objects.count()
    
    now = timezone.now()
    # --- MONTHLY DATA (Last 6 Months) ---
    months = []
    enquiry_data = []
    quiz_data_month = []
    
    for i in range(5, -1, -1):
        month_date = now - timedelta(days=30*i)
        month_start = month_date.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        
        if i == 0:
            month_end = now
        else:
            if month_start.month < 12:
                next_month = month_start.replace(month=month_start.month + 1)
            else:
                next_month = month_start.replace(year=month_start.year + 1, month=1)
            month_end = next_month - timedelta(seconds=1)
        
        months.append(month_start.strftime('%b'))
        enquiry_data.append(Enquiry.objects.filter(created_at__gte=month_start, created_at__lte=month_end).count())
        quiz_data_month.append(UserQuizAttempt.objects.filter(completed_at__gte=month_start, completed_at__lte=month_end, is_submitted=True).count())
    
    # --- WEEKLY DATA (Last 7 Days) ---
    week_labels = []
    quiz_data_week = []
    for i in range(6, -1, -1):
        day = now - timedelta(days=i)
        day_start = day.replace(hour=0, minute=0, second=0, microsecond=0)
        day_end = day.replace(hour=23, minute=59, second=59, microsecond=999999)
        
        week_labels.append(day.strftime('%a')) # Mon, Tue, etc.
        quiz_data_week.append(UserQuizAttempt.objects.filter(completed_at__gte=day_start, completed_at__lte=day_end, is_submitted=True).count())

    context = {
        'total_customers': total_customers,
        # 'total_quiz_attempts': total_quiz_attempts,
        'total_quiz_submitted': total_quiz_submitted,
        'total_enquiries': total_enquiries,
        'chart_months': months,
        'enquiry_chart_data': enquiry_data,
        'quiz_chart_data_month': quiz_data_month,
        'week_labels': week_labels,
        'quiz_chart_data_week': quiz_data_week,
    }
    
    return render(request, 'index.html', context)

@login_required(login_url='dashboard:admin-login')
def admin_profile(request):
    """Admin profile page view - requires login but allows any staff/admin user."""
    # Additional check to ensure only staff/admin users can access
    if not (request.user.is_staff or request.user.is_superuser or request.user.role in ['admin', 'superadmin', 'staff']):
        messages.error(request, "You are not authorized to access this page.")
        return redirect('dashboard:admin-login')
    
    return render(request, 'admin_profile.html', {
        'user': request.user
    })

@login_required(login_url='dashboard:admin-login')
def admin_edit_profile(request):
    """View to edit admin profile information."""
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, "You are not authorized to access this page.")
        return redirect('dashboard:admin-login')
    
    if request.method == 'POST':
        form = AdminProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully.")
            return redirect('dashboard:admin_profile')
    else:
        form = AdminProfileForm(instance=request.user)
    
    return render(request, 'admin_edit_profile.html', {'form': form})

@login_required(login_url='dashboard:admin-login')
def admin_change_password(request):
    """View to change admin password."""
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, "You are not authorized to access this page.")
        return redirect('dashboard:admin-login')
    
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # Important to keep the user logged in
            messages.success(request, "Password updated successfully.")
            return redirect('dashboard:admin_profile')
    else:
        form = PasswordChangeForm(request.user)
    
    return render(request, 'admin_change_password.html', {'form': form})