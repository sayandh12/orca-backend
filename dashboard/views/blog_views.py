from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone
from django.http import JsonResponse

from dashboard.decorators import superadmin_required
from blogs.models import Blog

# ==================== BLOG LIST ====================
@superadmin_required
def blog_list(request):
    from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
    
    # Get all blogs excluding deleted ones
    all_blogs = Blog.objects.filter(is_deleted=False).order_by('-created_at')
    published_blogs = Blog.objects.filter(status='published', is_deleted=False)
    
    # Calculate statistics
    total_blogs = all_blogs.count()
    published_blogs_count = published_blogs.count()
    draft_blogs_count = all_blogs.filter(status='draft').count()
    
    # Blogs created this month
    current_month = timezone.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    this_month_count = all_blogs.filter(created_at__gte=current_month).count()
    
    # Pagination
    paginator = Paginator(all_blogs, 15)  # 15 blogs per page
    page = request.GET.get('page')
    
    try:
        blogs = paginator.page(page)
    except PageNotAnInteger:
        # If page is not an integer, deliver first page
        blogs = paginator.page(1)
    except EmptyPage:
        # If page is out of range, deliver last page
        blogs = paginator.page(paginator.num_pages)
    
    return render(request, "blogs/blog_list.html", {
        "blogs": blogs,  # Now paginated blogs
        "total_blogs": total_blogs,
        "published_blogs_count": published_blogs_count,
        "draft_blogs_count": draft_blogs_count,
        "this_month_count": this_month_count,
    })


# ==================== BLOG CREATE ====================
@superadmin_required
def blog_create(request):
    if request.method == "POST":
        from django.db import transaction
        
        try:
            with transaction.atomic():  # Ensure atomic transaction
                title = request.POST.get("title")
                content = request.POST.get("content")
                meta_title = request.POST.get("meta_title")
                meta_description = request.POST.get("meta_description")
                meta_keywords = request.POST.get("meta_keywords")
                status = request.POST.get("status", "published")

                # Debug: Print received data
                print(f"DEBUG - Blog creation data: title='{title}', status='{status}', content_length={len(content) if content else 0}")

                # Validate required fields
                if not title or not title.strip():
                    messages.error(request, "Blog title is required.")
                    return render(request, "blogs/blog_create.html", {
                        "title": title,
                        "content": content,
                        "status": status,
                        "meta_title": meta_title,
                        "meta_description": meta_description,
                        "meta_keywords": meta_keywords
                    })

                if not content or not content.strip():
                    messages.error(request, "Blog content is required.")
                    return render(request, "blogs/blog_create.html", {
                        "title": title,
                        "content": content,
                        "status": status,
                        "meta_title": meta_title,
                        "meta_description": meta_description,
                        "meta_keywords": meta_keywords
                    })

                # Validate content length (prevent extremely large content)
                if len(content) > 1000000:  # 1MB limit
                    messages.error(request, "Blog content is too large. Please reduce the content size.")
                    return render(request, "blogs/blog_create.html", {
                        "title": title,
                        "content": content,
                        "status": status,
                        "meta_title": meta_title,
                        "meta_description": meta_description,
                        "meta_keywords": meta_keywords
                    })

                # Create blog instance
                blog = Blog(
                    title=title.strip(),
                    content=content,
                    meta_title=meta_title.strip() if meta_title else "",
                    meta_description=meta_description.strip() if meta_description else "",
                    meta_keywords=meta_keywords.strip() if meta_keywords else "",
                    status=status,
                    author=request.user
                )

                # Handle file upload with validation
                if request.FILES.get("image"):
                    image_file = request.FILES["image"]
                    
                    # Validate file size (max 10MB)
                    if image_file.size > 10 * 1024 * 1024:
                        messages.error(request, "Image file is too large. Maximum size is 10MB.")
                        return render(request, "blogs/blog_create.html", {
                        "title": title,
                        "content": content,
                        "status": status,
                        "meta_title": meta_title,
                        "meta_description": meta_description,
                        "meta_keywords": meta_keywords
                    })
                    
                    # Validate file type
                    allowed_types = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif', 'image/bmp', 'image/webp', 'image/svg+xml']
                    if image_file.content_type not in allowed_types:
                        messages.error(request, "Invalid image format. Please use JPG, PNG, GIF, BMP, WebP, or SVG.")
                        return render(request, "blogs/blog_create.html", {
                        "title": title,
                        "content": content,
                        "status": status,
                        "meta_title": meta_title,
                        "meta_description": meta_description,
                        "meta_keywords": meta_keywords
                    })
                    
                    blog.image = image_file
                    print(f"DEBUG - Image uploaded: {blog.image.name}")

                # Save blog object
                # Blog.save() handles slug generation and uniqueness internally
                blog.save()
                print(f"DEBUG - Blog saved successfully: {blog.title} (ID: {blog.id})")
                
                messages.success(request, f"Blog '{blog.title}' created successfully.")
                return redirect("dashboard:blog_list")
                
        except Exception as e:
            # Handle any database errors gracefully
            target_error = str(e)
            if "UNIQUE constraint failed: blogs_blog.slug" in target_error:
                 target_error = "A blog with a similar title already exists. Please modify the title slightly."
            
            messages.error(request, f"Error creating blog: {target_error}")
            return render(request, "blogs/blog_create.html", {
                        "title": request.POST.get("title"),
                        "content": request.POST.get("content"),
                        "status": request.POST.get("status"),
                        "meta_title": request.POST.get("meta_title"),
                        "meta_description": request.POST.get("meta_description"),
                        "meta_keywords": request.POST.get("meta_keywords")
                    })

    return render(request, "blogs/blog_create.html")


# ==================== BLOG EDIT ====================
@superadmin_required
def blog_edit(request, id):
    blog = get_object_or_404(Blog, id=id)

    if request.method == "POST":
        try:
            title = request.POST.get("title")
            content = request.POST.get("content")
            
            # Validate required fields
            if not title or not title.strip():
                messages.error(request, "Blog title is required.")
                return render(request, "blogs/blog_edit.html", {"blog": blog})

            if not content or not content.strip():
                messages.error(request, "Blog content is required.")
                return render(request, "blogs/blog_edit.html", {"blog": blog})

            blog.title = title.strip()
            blog.content = content
            blog.meta_title = request.POST.get("meta_title", "")
            blog.meta_description = request.POST.get("meta_description", "")
            blog.meta_keywords = request.POST.get("meta_keywords", "")
            blog.status = request.POST.get("status", "published")

            # Handle file upload with validation
            if request.FILES.get("image"):
                image_file = request.FILES["image"]
                
                # Validate file size (max 10MB)
                if image_file.size > 10 * 1024 * 1024:
                    messages.error(request, "Image file is too large. Maximum size is 10MB.")
                    return render(request, "blogs/blog_edit.html", {"blog": blog})
                
                # Validate file type
                allowed_types = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif', 'image/bmp', 'image/webp', 'image/svg+xml']
                if image_file.content_type not in allowed_types:
                    messages.error(request, "Invalid image format. Please use JPG, PNG, GIF, BMP, WebP, or SVG.")
                    return render(request, "blogs/blog_edit.html", {"blog": blog})
                
                blog.image = image_file

            blog.save()
            print(f"DEBUG - Blog updated successfully: {blog.title} (ID: {blog.id})")
            
            messages.success(request, f"Blog '{blog.title}' updated successfully.")
            return redirect("dashboard:blog_list")
            
        except Exception as e:
            # Handle any database errors gracefully
            print(f"DEBUG - Error updating blog: {str(e)}")
            messages.error(request, f"Error updating blog: {str(e)}")

    return render(request, "blogs/blog_edit.html", {"blog": blog})


# ==================== BLOG DELETE ====================
@superadmin_required
def blog_delete(request, id):
    blog = get_object_or_404(Blog, id=id, is_deleted=False)

    if request.method == "POST":
        try:
            blog_title = blog.title
            # Soft delete: set is_deleted to True instead of actually deleting
            blog.is_deleted = True
            blog.save(update_fields=['is_deleted'])
            
            # Handle AJAX requests
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': True, 'message': f"Blog '{blog_title}' has been deleted successfully."})
            
            # Handle regular form submissions
            messages.success(request, f"Blog '{blog_title}' has been deleted successfully.")
            return redirect("dashboard:blog_list")
        except Exception as e:
            # Handle errors for both AJAX and regular requests
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'message': f"Error deleting blog: {str(e)}"})
            
            messages.error(request, f"Error deleting blog: {str(e)}")
            return redirect("dashboard:blog_list")

    # If GET request, show delete confirmation page
    return render(request, "blogs/blog_delete.html", {"blog": blog})


# ==================== BLOG DETAIL ====================
@superadmin_required
def blog_detail(request, id):
    blog = get_object_or_404(Blog, id=id)
    return render(request, "blogs/blog_detail.html", {
        "blog": blog
    })