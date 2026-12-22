from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_safe
from .forms import CategoryForm
from .models import Category


@require_safe
def category_list(request):
    categories = Category.objects.all()
    return render(request, "categories/category_list.html", {"categories": categories})


@require_safe
def category_detail(request, pk):
    category = get_object_or_404(Category, pk=pk)
    return render(request, "categories/category_detail.html", {"category": category})


@require_http_methods(["GET", "POST"])
def category_create(request):
    if request.method == "POST":
        form = CategoryForm(request.POST)
        if form.is_valid():
            category = form.save()
            return redirect("category_detail", pk=category.pk)
    else:
        form = CategoryForm()
    return render(request, "categories/category_form.html", {"form": form})


@require_http_methods(["GET", "POST"])
def category_edit(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == "POST":
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            category = form.save()
            return redirect("category_detail", pk=category.pk)
    else:
        form = CategoryForm(instance=category)
    return render(
        request, "categories/category_form.html",
        {"form": form, "category": category},
    )


@require_http_methods(["GET", "POST"])
def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == "POST":
        category.delete()
        return redirect("category_list")
    return render(
        request, "categories/category_confirm_delete.html", {"category": category}
    )
