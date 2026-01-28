from django.contrib import admin
from .models import Conversation, Message


admin.site.register(Conversation)
admin.site.register(Message)
'''class MessageInline(admin.TabularInline):
    model = Message
    extra = 0
    fields = ['sender', 'receiver', 'content', 'is_read', 'created_at']
    readonly_fields = ['created_at']
    can_delete = False


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ['__str__', 'buyer', 'seller', 'product', 'created_at', 'last_message_at']
    list_filter = ['created_at', 'last_message_at']
    search_fields = ['buyer__username', 'seller__username', 'product__title']
    date_hierarchy = 'created_at'
    readonly_fields = ['created_at', 'updated_at', 'last_message_at', 'last_message_preview']
    inlines = [MessageInline]

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('buyer', 'seller', 'product')


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['sender', 'receiver', 'conversation', 'is_read', 'created_at']
    list_filter = ['is_read', 'created_at']
    search_fields = ['sender__username', 'receiver__username', 'content']
    date_hierarchy = 'created_at'
    readonly_fields = ['created_at', 'read_at']

    fieldsets = (
        ('Message Information', {
            'fields': ('conversation', 'sender', 'receiver', 'content', 'attachment')
        }),
        ('Status', {
            'fields': ('is_read', 'read_at', 'created_at')
        }),
    )

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('sender', 'receiver', 'conversation')'''