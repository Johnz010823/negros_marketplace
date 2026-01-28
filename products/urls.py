from django.urls import path
from . import views

app_name = 'products'

urlpatterns = [
    # Public browsing - No authentication required

    path('', views.homepage, name='homepage'),
    path('products/', views.product_list, name='product_list'),
    path('product/<slug:slug>/', views.product_detail, name='product_detail'),
    path('category/<slug:slug>/', views.category_products, name='category_products'),

    # Authentication-required actions
    path('product/<slug:slug>/buy/', views.initiate_purchase, name='initiate_purchase'),
    path('product/<slug:slug>/favorite/', views.toggle_favorite, name='toggle_favorite'),

    # User-specific pages
    path('my-favorites/', views.my_favorites, name='my_favorites'),
    path('my-products/', views.my_products, name='my_products'),

    # Seller product management
    path('product/create/', views.product_create, name='product_create'),
    path('product/<int:pk>/edit/', views.product_edit, name='product_edit'),
    path('product/<int:pk>/delete/', views.product_delete, name='product_delete'),
]