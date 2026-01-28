# Create this file: negros_marketplace/views.py (or add to existing)
from django.shortcuts import render

def home(request):
    """Homepage view"""
    return render(request, 'home.html')

# Then in your urls.py, import this view:
# from negros_marketplace.views import home
#
# And use it like:
# path('', home, name='home'),