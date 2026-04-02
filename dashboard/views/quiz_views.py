from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from dashboard.decorators import superadmin_required
from quiz.models import FinancialQuiz, QuizQuestion
from dashboard.forms import QuizForm, QuestionForm, OptionFormSet

#Quiz

@superadmin_required
def quiz_list(request):
    """List all financial quizzes."""
    quizzes = FinancialQuiz.objects.all().order_by('-created_at')
    return render(request, 'quiz/quiz_list.html', {'quizzes': quizzes})

@superadmin_required
def quiz_create(request):
    """Create a new financial quiz."""
    if request.method == 'POST':
        form = QuizForm(request.POST)
        if form.is_valid():
            quiz = form.save()
            messages.success(request, "Quiz created successfully.")
            return redirect('dashboard:quiz_detail', pk=quiz.pk)
    else:
        form = QuizForm()
    
    return render(request, 'quiz/quiz_form.html', {'form': form, 'title': 'Add Quiz'})

@superadmin_required
def quiz_update(request, pk):
    """Update an existing financial quiz."""
    quiz = get_object_or_404(FinancialQuiz, pk=pk)
    if request.method == 'POST':
        form = QuizForm(request.POST, instance=quiz)
        if form.is_valid():
            form.save()
            messages.success(request, "Quiz updated successfully.")
            return redirect('dashboard:quiz_detail', pk=quiz.pk)
    else:
        form = QuizForm(instance=quiz)
    
    return render(request, 'quiz/quiz_form.html', {'form': form, 'title': 'Edit Quiz'})

@superadmin_required
def quiz_delete(request, pk):
    """Delete a financial quiz."""
    quiz = get_object_or_404(FinancialQuiz, pk=pk)
    if request.method == 'POST':
        quiz.delete()
        messages.success(request, "Quiz deleted successfully.")
        return redirect('dashboard:quiz_list')
    
    return render(request, 'quiz/quiz_confirm_delete.html', {'object': quiz})

@superadmin_required
def quiz_detail(request, pk):
    """View quiz details and list its questions."""
    quiz = get_object_or_404(FinancialQuiz, pk=pk)
    questions = quiz.questions.all().order_by('order')
    return render(request, 'quiz/quiz_detail.html', {'quiz': quiz, 'questions': questions})


#Question

@superadmin_required
def question_create(request, quiz_id):
    """Create a new question for a quiz, with options."""
    quiz = get_object_or_404(FinancialQuiz, pk=quiz_id)
    
    if request.method == 'POST':
        form = QuestionForm(request.POST)
        formset = OptionFormSet(request.POST)
        
        if form.is_valid() and formset.is_valid():
            question = form.save(commit=False)
            question.quiz = quiz
            
            # Auto-calculate order
            last_question = quiz.questions.order_by('order').last()
            question.order = last_question.order + 1 if last_question else 1
            
            question.save()
            
            formset.instance = question
            formset.save()
            
            messages.success(request, "Question added successfully.")
            return redirect('dashboard:quiz_detail', pk=quiz.pk)
    else:
        form = QuestionForm()
        formset = OptionFormSet()
    
    return render(request, 'quiz/question_form.html', {
        'form': form,
        'formset': formset,
        'quiz': quiz,
        'title': 'Add Question'
    })

@superadmin_required
def question_detail(request, pk):
    """View details of a single question."""
    question = get_object_or_404(QuizQuestion, pk=pk)
    options = question.options.all().order_by('order')
    return render(request, 'quiz/question_detail.html', {'question': question, 'options': options})

@superadmin_required
def question_update(request, pk):
    """Update an existing question and its options."""
    question = get_object_or_404(QuizQuestion, pk=pk)
    quiz = question.quiz
    
    if request.method == 'POST':
        form = QuestionForm(request.POST, instance=question)
        formset = OptionFormSet(request.POST, instance=question)
        
        if form.is_valid() and formset.is_valid():
            form.save()
            formset.save()
            messages.success(request, "Question updated successfully.")
            return redirect('dashboard:quiz_detail', pk=quiz.pk)
    else:
        form = QuestionForm(instance=question)
        formset = OptionFormSet(instance=question)
    
    return render(request, 'quiz/question_form.html', {
        'form': form,
        'formset': formset,
        'quiz': quiz,
        'title': 'Edit Question'
    })

@superadmin_required
def question_delete(request, pk):
    """Delete a question."""
    question = get_object_or_404(QuizQuestion, pk=pk)
    quiz = question.quiz
    
    if request.method == 'POST':
        question.delete()
        
        # Reorder remaining questions
        remaining_questions = quiz.questions.all().order_by('order')
        for index, q in enumerate(remaining_questions, start=1):
            if q.order != index:
                q.order = index
                q.save(update_fields=['order'])
                
        messages.success(request, "Question deleted successfully.")
        return redirect('dashboard:quiz_detail', pk=quiz.pk)
    
    return render(request, 'quiz/question_confirm_delete.html', {'object': question})
