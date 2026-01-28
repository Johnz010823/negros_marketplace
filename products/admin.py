from django.contrib import admin
from .models import Category, Product, ProductImage, Favorite


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'icon', 'created_at']
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ['name', 'description']
    list_filter = ['created_at']


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 3
    fields = ['image', 'alt_text', 'order']


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['title', 'seller', 'category', 'price', 'status', 'quantity', 'created_at', 'views_count']
    list_filter = ['status', 'category', 'created_at', 'condition']
    search_fields = ['title', 'description', 'seller__username']
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ['views_count', 'favorites_count', 'created_at', 'updated_at']
    date_hierarchy = 'created_at'
    inlines = [ProductImageInline]

    fieldsets = (
        ('Basic Information', {
            'fields': ('seller', 'category', 'title', 'slug', 'description')
        }),
        ('Pricing & Availability', {
            'fields': ('price', 'status', 'condition', 'quantity', 'location')
        }),
        ('Media', {
            'fields': ('main_image',)
        }),
        ('SEO', {
            'fields': ('meta_description',),
            'classes': ('collapse',)
        }),
        ('Statistics', {
            'fields': ('views_count', 'favorites_count', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
        ('Featured', {
            'fields': ('featured_until',),
            'classes': ('collapse',)
        }),
    )


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ['product', 'alt_text', 'order', 'uploaded_at']
    list_filter = ['uploaded_at']
    search_fields = ['product__title', 'alt_text']


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ['user', 'product', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'product__title']
    date_hierarchy = 'created_at'