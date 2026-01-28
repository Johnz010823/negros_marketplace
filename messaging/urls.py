from django.urls import path
from . import views

app_name = 'messaging'

urlpatterns = [
    path('inbox/', views.inbox, name='inbox'),
    #path('conversation/<int:conversation_id>/', views.conversation, name='conversation'),
   # path('start/<str:username>/', views.start_conversation, name='start_conversation'),
    #path('unread-count/', views.unread_count, name='unread_count'),
    #path('conversation/<int:conversation_id>/', views.conversation, name='conversation'),
    #path('start/<slug:product_slug>/', views.start_conversation, name='start_conversation'),
    #path('conversation/<int:pk>/mark-read/', views.mark_conversation_read, name='mark_conversation_read'),

    # AJAX endpoints
    #path('conversation/<int:pk>/send/', views.send_quick_message, name='send_quick_message'),
    #path('unread-count/', views.unread_count, name='unread_count'),
]