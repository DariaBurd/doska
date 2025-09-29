from django.urls import path
from . import views

urlpatterns = [
    path('', views.advertisement_list, name='advertisement_list'),  
    path('create/', views.create_advertisement, name='create_advertisement'),
    path('<int:pk>/', views.advertisement_detail, name='advertisement_detail'),
    path('<int:pk>/response/', views.response_to_advertisement, name='response_to_advertisement'),
    path('my-responses/', views.my_responses, name='my_responses'),
    path('response/<int:pk>/accept/', views.accept_response, name='accept_response'),
    path('response/<int:pk>/delete/', views.delete_response, name='delete_response'),
]