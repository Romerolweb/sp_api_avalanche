from django.shortcuts import render
from django.http import HttpResponse
#todo import and use python-amazon-sp-api


import requests
# Create your views here.
# def users(request):
#     #pull data from third party rest api
#     response = requests.get('https://jsonplaceholder.typicode.com/users')

#     #convert reponse data into json
#     users = response.json()
#     print(users)

#     return render(request, "users.html", {'users': users})
#     pass

def spApiShowToken():
    print("hello")