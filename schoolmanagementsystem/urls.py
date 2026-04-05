"""
URL configuration for schoolmanagementsystem project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from skullapp import views

urlpatterns = [
    path('admin/', admin.site.urls),



    path('admin/', admin.site.urls),
    path('index', views.index, name='index'),
    path('students/', views.student_list, name='student_list'),
    path('fees/', views.fee_list, name='fee_list'),
    path('results/', views.result_list, name='result_list'),
    path('show/', views.show, name='show'),
    path('edit/<int:id>/', views.edit, name='edit_student'),
    path('delete/<int:id>/', views.delete, name='delete_student'),
    path('',views.register, name = 'register'),
    path('login/',views.login_user, name = 'login'),

    
    #MPESA URLS
    path('pay/', views.pay, name='pay'),
    path('stk/', views.stk, name='stk'),
    path('token/', views.token, name='token'),
    path('transactions/', views.Transaction, name='transactions'),  
]

