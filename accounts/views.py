from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import Profile


def user_login(request):
    """Handle user login"""
    if request.user.is_authenticated:
        return redirect('products:homepage')

    next_url = request.GET.get('next', 'products:homepage')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {username}!')
                redirect_to = request.POST.get('next', next_url)
                return redirect(redirect_to)
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = AuthenticationForm()

    return render(request, 'accounts/login.html', {'form': form, 'next': next_url})


def user_register(request):
    """Handle user registration"""
    if request.user.is_authenticated:
        return redirect('products:homepage')

    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Account created for {username}! You can now log in.')
            login(request, user)
            return redirect('products:homepage')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = UserCreationForm()

    return render(request, 'accounts/register.html', {'form': form})


@login_required
def user_logout(request):
    """Handle user logout"""
    logout(request)
    messages.info(request, 'You have been logged out successfully.')
    return redirect('products:homepage')


@login_required
def dashboard(request):
    """User dashboard"""
    # Get user's products
    from products.models import Product
    user_products = Product.objects.filter(seller=request.user).order_by('-created_at')[:5]

    # Get user's favorites
    from products.models import Favorite
    favorites = Favorite.objects.filter(user=request.user).select_related('product')[:5]

    # Get unread messages count
    from messaging.models import Message
    unread_messages = Message.objects.filter(receiver=request.user, is_read=False).count()

    # Get user's conversations
    from messaging.models import Conversation
    recent_conversations = Conversation.objects.filter(
        buyer=request.user
    ) | Conversation.objects.filter(
        seller=request.user
    )
    recent_conversations = recent_conversations.order_by('-last_message_at')[:5]

    context = {
        'user_products': user_products,
        'favorites': favorites,
        'unread_messages': unread_messages,
        'recent_conversations': recent_conversations,
    }

    return render(request, 'accounts/dashboard.html', context)


@login_required
def profile_view(request, username):
    """View user profile"""
    user = get_object_or_404(User, username=username)
    profile = user.profile

    # Get user's products
    from products.models import Product
    user_products = Product.objects.filter(
        seller=user,
        status='available'
    ).order_by('-created_at')

    context = {
        'profile_user': user,
        'profile': profile,
        'user_products': user_products,
        'is_own_profile': request.user == user,
    }

    return render(request, 'accounts/profile_view.html', context)


@login_required
def profile_edit(request):
    """Edit user profile"""
    profile = request.user.profile

    if request.method == 'POST':
        # Update user info
        request.user.first_name = request.POST.get('first_name', '')
        request.user.last_name = request.POST.get('last_name', '')
        request.user.email = request.POST.get('email', '')
        request.user.save()

        # Update profile
        profile.bio = request.POST.get('bio', '')
        profile.phone_number = request.POST.get('phone_number', '')
        profile.location = request.POST.get('location', '')
        profile.role = request.POST.get('role', 'buyer')

        # Handle profile picture upload
        if request.FILES.get('profile_picture'):
            profile.profile_picture = request.FILES['profile_picture']

        profile.save()
        messages.success(request, 'Profile updated successfully!')
        return redirect('accounts:profile_view', username=request.user.username)

    return render(request, 'accounts/profile_edit.html', {'profile': profile})