import requests
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from .models import *
from django.views.decorators.csrf import csrf_exempt

from requests.auth import HTTPBasicAuth
from django.http import HttpResponse

import json

from skullapp.credentials import MpesaAccessToken, LipanaMpesaPpassword


# ----------------------
# Home / Dashboard
# ----------------------
def index(request):
    total_students = Student.objects.count()
    total_fees = Fee.objects.count()
    return render(request, 'index.html', {
        'total_students': total_students,
        'total_fees': total_fees
    })

# ----------------------
# Student Views
# ----------------------
def student_list(request):
    # Handle search (optional)
    q = request.GET.get('q', '')
    if q:
        students = Student.objects.filter(first_name__icontains=q) | Student.objects.filter(last_name__icontains=q)
    else:
        students = Student.objects.all()

    # Handle Add New Student form submission
    if request.method == 'POST':
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        gender = request.POST.get('gender')
        classroom_id = request.POST.get('classroom')

        if first_name and last_name and gender and classroom_id:
            classroom = get_object_or_404(ClassRoom, id=classroom_id)
            Student.objects.create(
                first_name=first_name,
                last_name=last_name,
                gender=gender,
                classroom=classroom,
                admission_number=f"ADM{Student.objects.count()+1:03d}",
                date_of_birth="2000-01-01",  # or a real field if you collect DOB
                parent_contact="N/A"         # default placeholder
            )
            messages.success(request, f"{first_name} added successfully!")
            return redirect('student_list')

    # Pass both students and classrooms to template
    classrooms = ClassRoom.objects.all()

    return render(request, 'students/student_list.html', {
        'students': students,
        'classrooms': classrooms
    })

def show(request):
    students = Student.objects.all()
    return render(request, 'viewers/show.html', {'students': students})

def edit(request, id):
    student = get_object_or_404(Student, id=id)
    
    if request.method == 'POST':
        student.first_name = request.POST.get('first_name')
        student.last_name = request.POST.get('last_name')
        
        classroom_id = request.POST.get('classroom')
        if classroom_id:
            student.classroom = get_object_or_404(ClassRoom, id=classroom_id)
        
        student.save()

        # Success message
        messages.success(request, 'Student updated successfully!')

        # Redirect to student list page
        return redirect('show')  # ✅ no arguments

    classrooms = ClassRoom.objects.all()
    return render(request, 'edit.html', {'editstudent': student, 'classrooms': classrooms})
def delete(request, id):
    student = get_object_or_404(Student, id=id)
    student.delete()
    messages.success(request, 'Student deleted successfully!')
    return redirect('/show')

# ----------------------
# Fee Views
# ----------------------
def fee_list(request):
    fees = Fee.objects.all()
    return render(request, 'fees/fee_list.html', {'fees': fees})

def fees_dashboard(request):
    fees = Fee.objects.all()
    return render(request, 'skullapp/fees.html', {'fees': fees})

# ----------------------
# Results Views
# ----------------------
def result_list(request):
    results = Result.objects.all()
    return render(request, 'results/result_list.html', {'results': results})

# ----------------------
# Authentication
# ----------------------
def register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if password != confirm_password:
            messages.error(request, "Passwords do not match")
            return render(request, 'login.html')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return render(request, 'login.html')

        user = User.objects.create_user(username=username, password=password)
        user.save()
        messages.success(request, "Account created successfully")
        return redirect('/login')

    return render(request, 'register.html')


def login_user(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            messages.success(request, "You are now logged in!")

            # Admin redirect
            if user.is_superuser:
                return redirect('/show')

            # Normal user redirect
            return redirect('/index')
        else:
            messages.error(request, "Invalid login credentials")

    return render(request, 'login.html')


#MPESA VIEWS
def token(request):
    consumer_key = '77bgGpmlOxlgJu6oEXhEgUgnu0j2WYxA'
    consumer_secret = 'viM8ejHgtEmtPTHd'
    api_URL = 'https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials'

    r = requests.get(api_URL, auth=HTTPBasicAuth(
        consumer_key, consumer_secret))
    mpesa_access_token = json.loads(r.text)
    validated_mpesa_access_token = mpesa_access_token["access_token"]

    return render(request, 'token.html', {"token":validated_mpesa_access_token})

def pay(request):
     return render(request, 'pay.html')




@csrf_exempt
def callback(request):
    data = json.loads(request.body)

    print(data)  # 👈 SEE REAL RESULT

    return HttpResponse("Callback received")

def format_phone(phone):
    if phone.startswith('0'):
        return '254' + phone[1:]
    elif phone.startswith('+254'):
        return phone[1:]
    return phone


def stk(request):
    if request.method == "POST":
        phone = format_phone(request.POST['phone'])
        amount = int(request.POST['amount'])

        access_token = MpesaAccessToken.validated_mpesa_access_token
        api_url = "https://sandbox.safaricom.co.ke/mpesa/stkpush/v1/processrequest"

        headers = {
            "Authorization": f"Bearer {access_token}"
        }

        request_data = {
            "BusinessShortCode": LipanaMpesaPpassword.Business_short_code,
            "Password": LipanaMpesaPpassword.decode_password,
            "Timestamp": LipanaMpesaPpassword.lipa_time,
            "TransactionType": "CustomerPayBillOnline",
            "Amount": amount,
            "PartyA": phone,
            "PartyB": LipanaMpesaPpassword.Business_short_code,
            "PhoneNumber": phone,
            "CallBackURL": "https://yourdomain.com/callback/",  # 👈 FIX THIS
            "AccountReference": "St.Lwenya School",
            "TransactionDesc": "fee payment"
        }

        response = requests.post(api_url, json=request_data, headers=headers)
        response_data = response.json()

        print(response_data)  # 👈 ALWAYS DEBUG

        if response_data.get("ResponseCode") == "0":
            checkout_id = response_data.get("CheckoutRequestID")

            return HttpResponse(
                f"STK Push sent successfully. Check your phone. ID: {checkout_id}"
            )
        else:
            return HttpResponse(
                f"Error: {response_data.get('errorMessage', 'Unknown error')}"
            )