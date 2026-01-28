from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import Product, Category, Favorite, ProductImage


def homepage(request):
    """Public homepage with featured products and categories"""
    featured_products = Product.objects.filter(
        status='available',
        featured_until__isnull=False
    ).select_related('seller', 'category').order_by('-featured_until')[:8]

    latest_products = Product.objects.filter(
        status='available'
    ).select_related('seller', 'category').order_by('-created_at')[:12]

    categories = Category.objects.annotate(
        product_count=Count('products', filter=Q(products__status='available'))
    ).filter(product_count__gt=0)[:8]

    context = {
        'featured_products': featured_products,
        'latest_products': latest_products,
        'categories': categories,
    }
    return render(request, 'products/homepage.html', context)


def product_list(request):
    """Public product listing with search and filters"""
    products = Product.objects.filter(status='available').select_related('seller', 'category')

    # Search
    query = request.GET.get('q')
    if query:
        products = products.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(category__name__icontains=query)
        )

    # Category filter
    category_slug = request.GET.get('category')
    category = None
    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=category)

    # Price range
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    if min_price:
        products = products.filter(price__gte=min_price)
    if max_price:
        products = products.filter(price__lte=max_price)

    # Sorting
    sort = request.GET.get('sort', '-created_at')
    valid_sorts = {
        'price_low': 'price',
        'price_high': '-price',
        'newest': '-created_at',
        'popular': '-views_count',
    }
    products = products.order_by(valid_sorts.get(sort, '-created_at'))

    # Pagination
    paginator = Paginator(products, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Get all categories for filter sidebar
    all_categories = Category.objects.annotate(
        product_count=Count('products', filter=Q(products__status='available'))
    ).filter(product_count__gt=0)

    context = {
        'page_obj': page_obj,
        'products': page_obj.object_list,
        'all_categories': all_categories,
        'current_category': category,
        'query': query,
        'current_sort': request.GET.get('sort', 'newest'),
    }
    return render(request, 'products/product_list.html', context)


def product_detail(request, slug):
    """Public product detail page - no login required for viewing"""
    product = get_object_or_404(
        Product.objects.select_related('seller', 'seller__profile', 'category'),
        slug=slug
    )

    # Increment view count (simple implementation)
    product.increment_views()

    # Get additional images
    additional_images = product.images.all()

    # Related products
    related_products = Product.objects.filter(
        category=product.category,
        status='available'
    ).exclude(id=product.id).select_related('seller', 'category')[:4]

    # Check if current user has favorited (only if authenticated)
    is_favorited = False
    if request.user.is_authenticated:
        is_favorited = Favorite.objects.filter(
            user=request.user,
            product=product
        ).exists()

    context = {
        'product': product,
        'additional_images': additional_images,
        'related_products': related_products,
        'is_favorited': is_favorited,
    }
    return render(request, 'products/product_detail.html', context)


def category_products(request, slug):
    """Products by category"""
    category = get_object_or_404(Category, slug=slug)
    products = Product.objects.filter(
        category=category,
        status='available'
    ).select_related('seller', 'category').order_by('-created_at')

    paginator = Paginator(products, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'category': category,
        'page_obj': page_obj,
        'products': page_obj.object_list,
    }
    return render(request, 'products/category_products.html', context)


@login_required
def initiate_purchase(request, slug):
    """
    This view is called when a user clicks 'Buy Now'
    Redirects to login if not authenticated (handled by @login_required)
    After login, user is redirected back here via ?next= parameter
    """
    product = get_object_or_404(Product, slug=slug)

    if not product.is_available:
        messages.error(request, 'This product is no longer available.')
        return redirect('products:product_detail', slug=slug)

    # Check if user is trying to buy their own product
    if product.seller == request.user:
        messages.error(request, 'You cannot purchase your own product.')
        return redirect('products:product_detail', slug=slug)

    # Store purchase intent in session for future checkout flow
    request.session['purchase_intent'] = {
        'product_id': product.id,
        'product_slug': slug,
    }

    # For now, redirect to messaging - in future, redirect to checkout
    messages.info(request, f'Contact the seller to complete your purchase of "{product.title}"')
    return redirect('messaging:start_conversation', product_slug=slug)


@login_required
@require_POST
def toggle_favorite(request, slug):
    """Toggle favorite status for a product (AJAX endpoint)"""
    product = get_object_or_404(Product, slug=slug)

    favorite, created = Favorite.objects.get_or_create(
        user=request.user,
        product=product
    )

    if not created:
        favorite.delete()
        is_favorited = False
        product.favorites_count = max(0, product.favorites_count - 1)
    else:
        is_favorited = True
        product.favorites_count += 1

    product.save(update_fields=['favorites_count'])

    return JsonResponse({
        'success': True,
        'is_favorited': is_favorited,
        'favorites_count': product.favorites_count,
    })


@login_required
def my_favorites(request):
    """User's favorited products"""
    favorites = Favorite.objects.filter(
        user=request.user
    ).select_related('product', 'product__seller', 'product__category').order_by('-created_at')

    paginator = Paginator(favorites, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'favorites': page_obj.object_list,
    }
    return render(request, 'products/my_favorites.html', context)


# ============================================
# SELLER PRODUCT MANAGEMENT VIEWS (Optional)
# ============================================

@login_required
def product_create(request):
    """Create a new product listing"""
    from django import forms

    class ProductForm(forms.ModelForm):
        class Meta:
            model = Product
            fields = ['category', 'title', 'description', 'price', 'condition',
                      'quantity', 'location', 'main_image', 'status']
            widgets = {
                'description': forms.Textarea(attrs={'rows': 5}),
            }

    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.seller = request.user
            product.save()
            messages.success(request, 'Product created successfully!')
            return redirect('products:product_detail', slug=product.slug)
    else:
        form = ProductForm()

    return render(request, 'products/product_form.html', {
        'form': form,
        'title': 'Create New Product'
    })


@login_required
def product_edit(request, pk):
    """Edit an existing product"""
    from django import forms

    product = get_object_or_404(Product, pk=pk)

    # Ensure only the seller can edit
    if product.seller != request.user:
        messages.error(request, 'You can only edit your own products.')
        return redirect('products:product_detail', slug=product.slug)

    class ProductForm(forms.ModelForm):
        class Meta:
            model = Product
            fields = ['category', 'title', 'description', 'price', 'condition',
                      'quantity', 'location', 'main_image', 'status']
            widgets = {
                'description': forms.Textarea(attrs={'rows': 5}),
            }

    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, 'Product updated successfully!')
            return redirect('products:product_detail', slug=product.slug)
    else:
        form = ProductForm(instance=product)

    return render(request, 'products/product_form.html', {
        'form': form,
        'product': product,
        'title': 'Edit Product'
    })


@login_required
def product_delete(request, pk):
    """Delete a product"""
    product = get_object_or_404(Product, pk=pk)

    # Ensure only the seller can delete
    if product.seller != request.user:
        messages.error(request, 'You can only delete your own products.')
        return redirect('products:product_detail', slug=product.slug)

    if request.method == 'POST':
        product.delete()
        messages.success(request, 'Product deleted successfully!')
        return redirect('accounts:dashboard')

    return render(request, 'products/product_confirm_delete.html', {
        'product': product
    })


@login_required
def my_products(request):
    """List all products for the current seller"""
    products = Product.objects.filter(
        seller=request.user
    ).select_related('category').order_by('-created_at')

    paginator = Paginator(products, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'products': page_obj.object_list,
    }
    return render(request, 'products/my_products.html', context)