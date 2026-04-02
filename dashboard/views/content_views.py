from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from dashboard.decorators import superadmin_required
from content.models import Module, Lesson

@login_required
@superadmin_required
def module_list(request):
    modules = Module.objects.all().order_by('order')
    total_modules = modules.count()
    total_lessons = Lesson.objects.count()
    
    context = {
        'modules': modules,
        'total_modules': total_modules,
        'total_lessons': total_lessons,
    }
    return render(request, 'content/module_list.html', context)

@login_required
@superadmin_required
def module_detail(request, pk):
    module = get_object_or_404(Module, pk=pk)
    lessons = module.lessons.all().order_by('order')
    return render(request, 'content/module_detail.html', {'module': module, 'lessons': lessons})


@login_required
@superadmin_required
def module_create(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        is_active = request.POST.get('is_active') == 'on'
        
        # Auto-calculate order
        last_module = Module.objects.order_by('order').last()
        order = last_module.order + 1 if last_module else 1

        module = Module.objects.create(
            title=title,
            description=description,
            order=order,
            is_active=is_active
        )
        messages.success(request, "Module created successfully.")
        return redirect('dashboard:module_list')
    
    return render(request, 'content/module_form.html')

@login_required
@superadmin_required
def module_update(request, pk):
    module = get_object_or_404(Module, pk=pk)
    if request.method == 'POST':
        module.title = request.POST.get('title')
        module.description = request.POST.get('description')
        module.is_active = request.POST.get('is_active') == 'on'
        module.save()
        messages.success(request, "Module updated successfully.")
        return redirect('dashboard:module_list')
    
    return render(request, 'content/module_form.html', {'module': module})

@login_required
@superadmin_required
def module_delete(request, pk):
    module = get_object_or_404(Module, pk=pk)
    if request.method == 'POST':
        module.delete()
        messages.success(request, "Module deleted successfully.")
        return redirect('dashboard:module_list')
    return render(request, 'content/module_confirm_delete.html', {'module': module})

@login_required
@superadmin_required
def lesson_create(request, module_id):
    module = get_object_or_404(Module, pk=module_id)
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        content = request.POST.get('content')
        video_url = request.POST.get('video_url')
        lesson_type = request.POST.get('type')
        duration_minutes = request.POST.get('duration_minutes', 0)
        is_active = request.POST.get('is_active') == 'on'
        
        # Auto-calculate order
        last_lesson = module.lessons.order_by('order').last()
        order = last_lesson.order + 1 if last_lesson else 1

        Lesson.objects.create(
            module=module,
            title=title,
            description=description,
            content=content,
            video_url=video_url,
            type=lesson_type,
            duration_minutes=duration_minutes,
            order=order,
            is_active=is_active
        )
        messages.success(request, "Lesson created successfully.")
        return redirect('dashboard:module_list')
    
    return render(request, 'content/lesson_form.html', {'module': module})

@login_required
@superadmin_required
def lesson_update(request, pk):
    lesson = get_object_or_404(Lesson, pk=pk)
    if request.method == 'POST':
        lesson.title = request.POST.get('title')
        lesson.description = request.POST.get('description')
        lesson.content = request.POST.get('content')
        lesson.video_url = request.POST.get('video_url')
        lesson.type = request.POST.get('type')
        lesson.duration_minutes = request.POST.get('duration_minutes', 0)
        lesson.is_active = request.POST.get('is_active') == 'on'
        lesson.save()
        messages.success(request, "Lesson updated successfully.")
        return redirect('dashboard:module_list')

    return render(request, 'content/lesson_form.html', {'lesson': lesson, 'module': lesson.module})

@login_required
@superadmin_required
def lesson_delete(request, pk):
    lesson = get_object_or_404(Lesson, pk=pk)
    if request.method == 'POST':
        lesson.delete()
        messages.success(request, "Lesson deleted successfully.")
        return redirect('dashboard:module_list')
    return render(request, 'content/lesson_confirm_delete.html', {'lesson': lesson})
