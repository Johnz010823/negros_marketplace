from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Q
from .models import Conversation, Message


@login_required
def start_conversation(request, username):
    """Start or continue a conversation with a user"""
    other_user = get_object_or_404(User, username=username)

    # Don't allow users to message themselves
    if other_user == request.user:
        messages.error(request, "You cannot message yourself.")
        return redirect('home')

    # Check if conversation already exists
    conversation = Conversation.objects.filter(
        Q(user1=request.user, user2=other_user) |
        Q(user1=other_user, user2=request.user)
    ).first()

    # If conversation doesn't exist, create it
    if not conversation:
        conversation = Conversation.objects.create(
            user1=request.user,
            user2=other_user
        )

    # Redirect to the conversation
    return redirect('messaging:conversation', conversation_id=conversation.id)


@login_required
def conversation(request, conversation_id):
    """View a specific conversation"""
    conversation = get_object_or_404(Conversation, id=conversation_id)

    # Make sure user is part of this conversation
    if request.user not in [conversation.user1, conversation.user2]:
        return redirect('messaging:inbox')

    # Mark messages as read
    Message.objects.filter(
        conversation=conversation,
        recipient=request.user,
        is_read=False
    ).update(is_read=True)

    # Handle new message submission
    if request.method == 'POST':
        content = request.POST.get('content', '').strip()
        if content:
            # Determine recipient
            recipient = conversation.user2 if conversation.user1 == request.user else conversation.user1

            Message.objects.create(
                conversation=conversation,
                sender=request.user,
                recipient=recipient,
                content=content
            )
            return redirect('messaging:conversation', conversation_id=conversation.id)

    # Get all messages in this conversation
    messages = conversation.messages.all().order_by('created_at')

    # Get the other user
    other_user = conversation.user2 if conversation.user1 == request.user else conversation.user1

    context = {
        'conversation': conversation,
        'messages': messages,
        'other_user': other_user,
    }

    return render(request, 'messaging/conversation.html', context)


@login_required
def inbox(request):
    """View all conversations"""
    conversations = Conversation.objects.filter(
        Q(user1=request.user) | Q(user2=request.user)
    ).order_by('-updated_at')

    context = {
        'conversations': conversations,
    }

    return render(request, 'messaging/inbox.html', context)


def unread_count(request):
    """AJAX endpoint to get unread message count"""
    from django.http import JsonResponse

    if not request.user.is_authenticated:
        return JsonResponse({'count': 0})

    count = Message.objects.filter(
        recipient=request.user,
        is_read=False
    ).count()

    return JsonResponse({'count': count})