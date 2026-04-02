from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from dashboard.decorators import superadmin_required
from quiz.models import FinancialArchetype, ArchetypeDimensionExpectation
from dashboard.forms import ArchetypeForm, ArchetypeDimensionExpectationForm


# Archetype


@superadmin_required
def archetype_list(request):
    """List all financial archetypes."""
    archetypes = FinancialArchetype.objects.all().order_by('name')
    return render(request, 'archetypes/archetype_list.html', {'archetypes': archetypes})

@superadmin_required
def archetype_create(request):
    """Create a new financial archetype."""
    if request.method == 'POST':
        form = ArchetypeForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Archetype created successfully.")
            return redirect('dashboard:archetype_list')
    else:
        form = ArchetypeForm()
    
    return render(request, 'archetypes/archetype_form.html', {'form': form, 'title': 'Add Archetype'})

@superadmin_required
def archetype_detail(request, pk):
    """View details of a single financial archetype, including its expectations."""
    archetype = get_object_or_404(FinancialArchetype, pk=pk)
    expectations = archetype.dimension_expectations.all().order_by('-dimension')
    return render(request, 'archetypes/archetype_detail.html', {
        'archetype': archetype,
        'expectations': expectations
    })

@superadmin_required
def archetype_update(request, pk):
    """Update an existing financial archetype."""
    archetype = get_object_or_404(FinancialArchetype, pk=pk)
    if request.method == 'POST':
        form = ArchetypeForm(request.POST, request.FILES, instance=archetype)
        if form.is_valid():
            form.save()
            messages.success(request, "Archetype updated successfully.")
            return redirect('dashboard:archetype_detail', pk=archetype.pk)
    else:
        form = ArchetypeForm(instance=archetype)
    
    return render(request, 'archetypes/archetype_form.html', {'form': form, 'title': 'Edit Archetype'})

@superadmin_required
def archetype_delete(request, pk):
    """Delete a financial archetype."""
    archetype = get_object_or_404(FinancialArchetype, pk=pk)
    if request.method == 'POST':
        archetype.delete()
        messages.success(request, "Archetype deleted successfully.")
        return redirect('dashboard:archetype_list')
    
    return render(request, 'archetypes/archetype_confirm_delete.html', {'object': archetype})


# Expectation

@superadmin_required
def expectation_create(request, archetype_id):
    """Add a dimension expectation to an archetype."""
    archetype = get_object_or_404(FinancialArchetype, pk=archetype_id)
    
    if request.method == 'POST':
        form = ArchetypeDimensionExpectationForm(request.POST)
        if form.is_valid():
            expectation = form.save(commit=False)
            expectation.archetype = archetype
            expectation.save()
            messages.success(request, "Expectation added successfully.")
            return redirect('dashboard:archetype_detail', pk=archetype.pk)
    else:
        form = ArchetypeDimensionExpectationForm()
        
    return render(request, 'archetypes/expectation_form.html', {
        'form': form, 
        'archetype': archetype,
        'title': f'Add Expectation for {archetype.name}'
    })

@superadmin_required
def expectation_update(request, pk):
    """Update a dimension expectation."""
    expectation = get_object_or_404(ArchetypeDimensionExpectation, pk=pk)
    archetype = expectation.archetype
    
    if request.method == 'POST':
        form = ArchetypeDimensionExpectationForm(request.POST, instance=expectation)
        if form.is_valid():
            form.save()
            messages.success(request, "Expectation updated successfully.")
            return redirect('dashboard:archetype_detail', pk=archetype.pk)
    else:
        form = ArchetypeDimensionExpectationForm(instance=expectation)
        
    return render(request, 'archetypes/expectation_form.html', {
        'form': form, 
        'archetype': archetype,
        'title': f'Edit Expectation for {archetype.name}'
    })

@superadmin_required
def expectation_delete(request, pk):
    """Delete a dimension expectation."""
    expectation = get_object_or_404(ArchetypeDimensionExpectation, pk=pk)
    archetype_id = expectation.archetype.pk
    
    if request.method == 'POST':
        expectation.delete()
        messages.success(request, "Expectation deleted successfully.")
        return redirect('dashboard:archetype_detail', pk=archetype_id)
    
    return render(request, 'archetypes/expectation_confirm_delete.html', {'object': expectation})

@superadmin_required
def manage_expectations(request, archetype_id):
    """Manage all dimension expectations for an archetype in bulk."""
    archetype = get_object_or_404(FinancialArchetype, pk=archetype_id)
    from dashboard.forms import ExpectationFormSet
    from quiz.models import QuizQuestion, ArchetypeDimensionExpectation
    
    # Ensure expectations exist for ALL dimensions
    for code, label in QuizQuestion.FINANCIAL_DIMENSION_CHOICES:
        ArchetypeDimensionExpectation.objects.get_or_create(
            archetype=archetype,
            dimension=code,
            defaults={'expected_score': 0, 'weight': 1.0}
        )
    
    # Get queryset ordered to match the CHOICES order if possible, or just by dimension
    # simple sort by dimension for now or we could implement custom sorting
    
    if request.method == 'POST':
        formset = ExpectationFormSet(request.POST, instance=archetype)
        if formset.is_valid():
            formset.save()
            messages.success(request, "Expectations updated successfully.")
            return redirect('dashboard:archetype_detail', pk=archetype.pk)
    else:
        # Extra=0 because we pre-filled everything
        # can_delete=False because we want to force keeping all dimensions
        from django.forms import inlineformset_factory
        from dashboard.forms import ArchetypeDimensionExpectationForm
        
        # Re-define formset with specific options for this view
        BulkExpectationFormSet = inlineformset_factory(
            FinancialArchetype,
            ArchetypeDimensionExpectation,
            form=ArchetypeDimensionExpectationForm,
            extra=0,
            can_delete=False
        )
        formset = BulkExpectationFormSet(
            instance=archetype,
            queryset=ArchetypeDimensionExpectation.objects.order_by('-dimension')
        )

    return render(request, 'archetypes/manage_expectations.html', {
        'formset': formset,
        'archetype': archetype,
        'title': f'Manage Expectations for {archetype.name}'
    })
