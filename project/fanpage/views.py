from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.http import JsonResponse
from .models import Advertisement, Response, Category
from .forms import AdvertisementForm, ResponseForm
from .tasks import send_newsletter

@login_required
def create_advertisement(request):
    if request.method == 'POST':
        form = AdvertisementForm(request.POST)
        if form.is_valid():
            advertisement = form.save(commit=False)
            advertisement.author = request.user
            advertisement.save()
            return redirect('advertisement_detail', pk=advertisement.pk)
    else:
        form = AdvertisementForm()
    return render(request, 'advertisements/create.html', {'form': form})

@login_required
def response_to_advertisement(request, pk):
    advertisement = get_object_or_404(Advertisement, pk=pk)
    if request.method == 'POST':
        form = ResponseForm(request.POST)
        if form.is_valid():
            response = form.save(commit=False)
            response.advertisement = advertisement
            response.author = request.user
            response.save()
            return redirect('advertisement_detail', pk=pk)
    else:
        form = ResponseForm()
    return render(request, 'advertisements/response.html', {'form': form, 'advertisement': advertisement})


@login_required
def my_responses(request):
    responses = Response.objects.filter(advertisement__author=request.user)

    advertisement_filter = request.GET.get('advertisement')
    if advertisement_filter and advertisement_filter != 'all':
        responses = responses.filter(advertisement_id=advertisement_filter)

    user_advertisements = Advertisement.objects.filter(author=request.user)

    return render(request, 'advertisements/my_responses.html', {
        'responses': responses,
        'user_advertisements': user_advertisements
    })


@login_required
def delete_response(request, pk):
    response = get_object_or_404(Response, pk=pk)
    if response.advertisement.author == request.user:
        response.delete()
    return redirect('my_responses')

@login_required
def accept_response(request, pk):
    response = get_object_or_404(Response, pk=pk)
    if response.advertisement.author == request.user:
        response.accepted = True
        response.save()
        response.send_acceptance_email()
    return redirect('my_responses')