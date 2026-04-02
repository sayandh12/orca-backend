from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from dashboard.decorators import superadmin_required
from quiz.models import FinancialProduct
from dashboard.forms import ProductForm

@superadmin_required
def product_list(request):
    """List all financial products."""
    products = FinancialProduct.objects.all().order_by('name')
    return render(request, 'products/product_list.html', {'products': products})

@superadmin_required
def product_detail(request, pk):
    """View details of a single financial product."""
    product = get_object_or_404(FinancialProduct, pk=pk)
    return render(request, 'products/product_detail.html', {'product': product})

@superadmin_required
def product_create(request):
    """Create a new financial product."""
    if request.method == 'POST':
        form = ProductForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Product created successfully.")
            return redirect('dashboard:product_list')
    else:
        form = ProductForm()
    
    return render(request, 'products/product_form.html', {'form': form, 'title': 'Add Product'})

@superadmin_required
def product_update(request, pk):
    """Update an existing financial product."""
    product = get_object_or_404(FinancialProduct, pk=pk)
    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, "Product updated successfully.")
            return redirect('dashboard:product_list')
    else:
        form = ProductForm(instance=product)
    
    return render(request, 'products/product_form.html', {'form': form, 'title': 'Edit Product'})

@superadmin_required
def product_delete(request, pk):
    """Delete a financial product."""
    product = get_object_or_404(FinancialProduct, pk=pk)
    if request.method == 'POST':
        product.delete()
        messages.success(request, "Product deleted successfully.")
        return redirect('dashboard:product_list')
    
    return render(request, 'products/product_confirm_delete.html', {'object': product})
