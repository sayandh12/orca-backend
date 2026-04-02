from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from accounts.models import CustomUser as User


def admin_login_view(request):
    """Admin Login (Only Staff/SuperAdmin allowed)"""

    if request.user.is_authenticated:
        return redirect("dashboard:index")

    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")

        user = authenticate(request, email=email, password=password)

        if user is None:
            messages.error(request, "Invalid email or password.")
            return render(request, "admin_login.html")

        # Allow staff or superadmin
        if not (user.is_staff or user.is_superuser):
            messages.error(request, "You are not authorized to access the admin portal.")
            return render(request, "admin_login.html")

        login(request, user)
        return redirect("dashboard:index")

    return render(request, "admin_login.html")



@login_required
def admin_logout_view(request):
    logout(request)
    return redirect("dashboard:admin-login")
