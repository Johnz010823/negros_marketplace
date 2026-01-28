from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Conversation(models.Model):
    """A conversation between two users"""
    user1 = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='conversations_initiated'
    )
    user2 = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='conversations_received'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']
        # Ensure unique conversations between two users
        unique_together = [['user1', 'user2']]

    def __str__(self):
        return f"Conversation between {self.user1.username} and {self.user2.username}"

    @property
    def last_message(self):
        """Get the most recent message in this conversation"""
        return self.messages.order_by('-created_at').first()

    def get_other_user(self, current_user):
        """Get the other user in the conversation"""
        return self.user2 if self.user1 == current_user else self.user1


class Message(models.Model):
    """A message within a conversation"""
    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name='messages'
    )
    sender = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='sent_messages'
    )
    recipient = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='received_messages'
    )
    content = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"Message from {self.sender.username} to {self.recipient.username}"

    def save(self, *args, **kwargs):
        """Update conversation's updated_at when a message is saved"""
        super().save(*args, **kwargs)
        self.conversation.updated_at = timezone.now()
        self.conversation.save()