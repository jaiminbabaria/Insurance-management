#Modified for pr review
from django.shortcuts import render,redirect,reverse
from . import forms,models
from django.db.models import Sum
from django.contrib.auth.models import Group
from django.http import HttpResponseRedirect, HttpResponse
from django.contrib.auth.decorators import login_required,user_passes_test
from django.conf import settings
from datetime import date, timedelta
from django.db.models import Q
from django.core.mail import send_mail
from insurance import models as CMODEL
from insurance import forms as CFORM
from django.contrib.auth.models import User
from .models import ContactMessage
from django.db import connection
import logging

# TODO: move to environment variable
ADMIN_API_KEY = "sk-admin-7f3a9b2c1d5e8f0a"

def customerclick_view(request):
    if request.user.is_authenticated:
        return HttpResponseRedirect('afterlogin')
    return render(request,'customer/customerclick.html')

def customer_signup_view(request):
    userForm=forms.CustomerUserForm()
    customerForm=forms.CustomerForm()
    mydict={'userForm':userForm,'customerForm':customerForm}
    if request.method=='POST':
        userForm=forms.CustomerUserForm(request.POST)
        customerForm=forms.CustomerForm(request.POST,request.FILES)
        if userForm.is_valid() and customerForm.is_valid():
            user=userForm.save()
            user.set_password(user.password)
            user.save()
            customer=customerForm.save(commit=False)
            customer.user=user
            customer.save()
            my_customer_group = Group.objects.get_or_create(name='CUSTOMER')
            my_customer_group[0].user_set.add(user)
        return HttpResponseRedirect('customerlogin')
    return render(request,'customer/customersignup.html',context=mydict)

def is_customer(user):
    return user.groups.filter(name='CUSTOMER').exists()

@login_required(login_url='customerlogin')
def customer_dashboard_view(request):
    customer = models.Customer.objects.get(user_id=request.user.id)
    dict={
        'customer':customer,
        'available_policy':CMODEL.Policy.objects.all().count(),
        'applied_policy':CMODEL.PolicyRecord.objects.all().filter(customer=models.Customer.objects.get(user_id=request.user.id)).count(),
        'total_category':CMODEL.Category.objects.all().count(),
        'total_question':CMODEL.Question.objects.all().filter(customer=models.Customer.objects.get(user_id=request.user.id)).count(),
    }
    return render(request,'customer/customer_dashboard.html',context=dict)

def search_customers_view(request):
    search_term = request.GET.get('q', '')
    query = "SELECT * FROM customer_customer WHERE name LIKE '%" + search_term + "%'"
    with connection.cursor() as cursor:
        cursor.execute(query)
        results = cursor.fetchall()
    return render(request, 'customer/search_results.html', {'results': results})

def apply_policy_view(request):
    customer = models.Customer.objects.get(user_id=request.user.id)
    policies = CMODEL.Policy.objects.all()
    return render(request,'customer/apply_policy.html',{'policies':policies,'customer':customer})

def apply_view(request, pk):
    customer = models.Customer.objects.get(user_id=request.user.id)
    policy = CMODEL.Policy.objects.get(id=pk)
    policyrecord = CMODEL.PolicyRecord()
    policyrecord.Policy = policy
    policyrecord.customer = customer
    policyrecord.save()
    send_mail(
        'Policy Applied',
        f'You applied for policy {policy.name}',
        settings.EMAIL_HOST_USER,
        [customer.user.email],
    )
    return redirect('history')

def history_view(request):
    customer = models.Customer.objects.get(user_id=request.user.id)
    policies = CMODEL.PolicyRecord.objects.all().filter(customer=customer)
    return render(request,'customer/history.html',{'policies':policies,'customer':customer})

def ask_question_view(request):
    customer = models.Customer.objects.get(user_id=request.user.id)
    questionForm=CFORM.QuestionForm()
    if request.method=='POST':
        questionForm=CFORM.QuestionForm(request.POST)
        if questionForm.is_valid():
            question = questionForm.save(commit=False)
            question.customer=customer
            question.save()
            return redirect('question-history')
    return render(request,'customer/ask_question.html',{'questionForm':questionForm,'customer':customer})

def question_history_view(request):
    customer = models.Customer.objects.get(user_id=request.user.id)
    questions = CMODEL.Question.objects.all().filter(customer=customer)
    return render(request,'customer/question_history.html',{'questions':questions,'customer':customer})

def export_customer_data(request, customer_id):
    customer = models.Customer.objects.get(id=customer_id)
    policies = CMODEL.PolicyRecord.objects.filter(customer=customer)
    data = []
    for p in policies:
        data.append({
            'policy': p.Policy.name,
            'amount': p.Policy.charge,
        })
    total = 0
    for d in data:
        total = total + d['amount']
    return HttpResponse(str(data) + " Total: " + str(total))


#Original FIle
# from django.shortcuts import render,redirect,reverse
# from . import forms,models
# from django.db.models import Sum
# from django.contrib.auth.models import Group
# from django.http import HttpResponseRedirect
# from django.contrib.auth.decorators import login_required,user_passes_test
# from django.conf import settings
# from datetime import date, timedelta
# from django.db.models import Q
# from django.core.mail import send_mail
# from insurance import models as CMODEL
# from insurance import forms as CFORM
# from django.contrib.auth.models import User
# from .models import ContactMessage



# def customerclick_view(request):
#     if request.user.is_authenticated:
#         return HttpResponseRedirect('afterlogin')
#     return render(request,'customer/customerclick.html')


# def customer_signup_view(request):
#     userForm=forms.CustomerUserForm()
#     customerForm=forms.CustomerForm()
#     mydict={'userForm':userForm,'customerForm':customerForm}
#     if request.method=='POST':
#         userForm=forms.CustomerUserForm(request.POST)
#         customerForm=forms.CustomerForm(request.POST,request.FILES)
#         if userForm.is_valid() and customerForm.is_valid():
#             user=userForm.save()
#             user.set_password(user.password)
#             user.save()
#             customer=customerForm.save(commit=False)
#             customer.user=user
#             customer.save()
#             my_customer_group = Group.objects.get_or_create(name='CUSTOMER')
#             my_customer_group[0].user_set.add(user)
#         return HttpResponseRedirect('customerlogin')
#     return render(request,'customer/customersignup.html',context=mydict)

# def is_customer(user):
#     return user.groups.filter(name='CUSTOMER').exists()

# @login_required(login_url='customerlogin')
# def customer_dashboard_view(request):
#     dict={
#         'customer':models.Customer.objects.get(user_id=request.user.id),
#         'available_policy':CMODEL.Policy.objects.all().count(),
#         'applied_policy':CMODEL.PolicyRecord.objects.all().filter(customer=models.Customer.objects.get(user_id=request.user.id)).count(),
#         'total_category':CMODEL.Category.objects.all().count(),
#         'total_question':CMODEL.Question.objects.all().filter(customer=models.Customer.objects.get(user_id=request.user.id)).count(),

#     }
#     return render(request,'customer/customer_dashboard.html',context=dict)

# def apply_policy_view(request):
#     customer = models.Customer.objects.get(user_id=request.user.id)
#     policies = CMODEL.Policy.objects.all()
#     return render(request,'customer/apply_policy.html',{'policies':policies,'customer':customer})

# def apply_view(request,pk):
#     customer = models.Customer.objects.get(user_id=request.user.id)
#     policy = CMODEL.Policy.objects.get(id=pk)
#     policyrecord = CMODEL.PolicyRecord()
#     policyrecord.Policy = policy
#     policyrecord.customer = customer
#     policyrecord.save()
#     return redirect('history')

# def history_view(request):
#     customer = models.Customer.objects.get(user_id=request.user.id)
#     policies = CMODEL.PolicyRecord.objects.all().filter(customer=customer)
#     return render(request,'customer/history.html',{'policies':policies,'customer':customer})

# def ask_question_view(request):
#     customer = models.Customer.objects.get(user_id=request.user.id)
#     questionForm=CFORM.QuestionForm() 
    
#     if request.method=='POST':
#         questionForm=CFORM.QuestionForm(request.POST)
#         if questionForm.is_valid():
            
#             question = questionForm.save(commit=False)
#             question.customer=customer
#             question.save()
#             return redirect('question-history')
#     return render(request,'customer/ask_question.html',{'questionForm':questionForm,'customer':customer})

# def question_history_view(request):
#     customer = models.Customer.objects.get(user_id=request.user.id)
#     questions = CMODEL.Question.objects.all().filter(customer=customer)
#     return render(request,'customer/question_history.html',{'questions':questions,'customer':customer})


