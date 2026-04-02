from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages

from dashboard.decorators import superadmin_required
from enquiry.models import Enquiry


# -----------------------------------------
# LIST ALL ENQUIRIES
# -----------------------------------------
@superadmin_required
def enquiry_list(request):
    from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
    from django.utils import timezone

    # Update session with current time to clear notification badge
    # Update database field for persistence
    if request.user.is_authenticated:
        request.user.last_enquiry_view_time = timezone.now()
        request.user.save(update_fields=['last_enquiry_view_time'])
    
    all_enquiries = Enquiry.objects.all().order_by('-created_at')
    
    # Calculate statistics for the cards
    total_enquiries = all_enquiries.count()
    new_enquiries_count = all_enquiries.filter(status='new').count()
    in_progress_enquiries_count = all_enquiries.filter(status='in_progress').count()
    resolved_enquiries_count = all_enquiries.filter(status='resolved').count()
    
    # Pagination
    paginator = Paginator(all_enquiries, 15)  # 15 enquiries per page
    page = request.GET.get('page')
    
    try:
        enquiries = paginator.page(page)
    except PageNotAnInteger:
        # If page is not an integer, deliver first page
        enquiries = paginator.page(1)
    except EmptyPage:
        # If page is out of range, deliver last page
        enquiries = paginator.page(paginator.num_pages)
    
    context = {
        'enquiries': enquiries,  # Now paginated enquiries
        'total_enquiries': total_enquiries,
        'new_enquiries_count': new_enquiries_count,
        'in_progress_enquiries_count': in_progress_enquiries_count,
        'resolved_enquiries_count': resolved_enquiries_count,
    }
    
    return render(request, "enquiries/enquiries_list.html", context)


# -----------------------------------------
# VIEW A SINGLE ENQUIRY
# -----------------------------------------
@superadmin_required
def enquiry_detail(request, id):
    enquiry = get_object_or_404(Enquiry, id=id)
    return render(request, "enquiries/enquiries_detail.html", {"enquiry": enquiry})


#------Status change-------
@superadmin_required
def update_enquiry_status(request, id, status):
    allowed_statuses = ["new", "in_progress", "resolved", "closed"]

    # Validate status
    if status not in allowed_statuses:
        messages.error(request, "Invalid status.")
        return redirect("dashboard:enquiry_detail", id=id)

    enquiry = get_object_or_404(Enquiry, id=id)

    enquiry.status = status
    enquiry.save()

    messages.success(
        request,
        f"Enquiry #{enquiry.id} marked as {status.replace('_', ' ').title()}."
    )

    return redirect("dashboard:enquiry_detail", id=id)
