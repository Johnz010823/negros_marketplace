from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Item
from .forms import ItemForm

def marketplace(request):
    items = Item.objects.all().order_by('-created_at')
    return render(request, 'marketplace/marketplace.html', {'items': items})
def marketplace_view(request):
    # Your marketplace logic here
    return render(request, 'marketplace/marketplace.html')
@login_required
def add_item(request):
    if request.method == 'POST':
        form = ItemForm(request.POST, request.FILES)
        if form.is_valid():
            item = form.save(commit=False)
            item.seller = request.user
            item.save()
            return redirect('marketplace')
    else:
        form = ItemForm()

    return render(request, 'marketplace/add_item.html', {'form': form})
