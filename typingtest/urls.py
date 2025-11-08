from django.urls import path
from . import views

app_name = 'typingtest'

urlpatterns = [
    path('', views.home, name='home'),
    path('test/', views.test_page, name='test'),
    path('save-result/', views.save_result, name='save_result'),
    path('results/<int:result_id>/', views.results, name='results'),
    path('history/', views.history, name='history'),
]