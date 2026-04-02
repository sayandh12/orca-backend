from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from dashboard.decorators import superadmin_required
from quiz.services.admin_service import AdminService

@superadmin_required
def user_list(request):
    """List all registered users."""
    from django.utils import timezone
    # Update session with current time to clear notification badge
    # Update database field for persistence
    if request.user.is_authenticated:
        request.user.last_user_view_time = timezone.now()
        request.user.save(update_fields=['last_user_view_time'])
    
    users, count = AdminService.list_users(request.GET)
    
    context = {
        'users': users,
        'total_count': count,
    }
    return render(request, "users/users_list.html", context)

@superadmin_required
def user_detail(request, user_id):
    """Display detailed information for a single user."""
    user_data, error = AdminService.get_user_details(user_id)
    
    if error:
        messages.error(request, error)
        return redirect('dashboard:user_list')
        
    context = {
        'user_data': user_data,
    }
    return render(request, "users/user_detail.html", context)
