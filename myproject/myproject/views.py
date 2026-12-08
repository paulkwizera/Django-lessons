
from django.http import HttpResponse

def home(request):
    return HttpResponse("Welcome to my portfolio!")

def user_list(request):
    return HttpResponse("Here is the list of users")

def profile_create(request, user_id):
    return HttpResponse(f"Create profile for user {user_id}")

def profile_detail(request, pk):
    return HttpResponse(f"Profile details: {pk}")

def profile_update(request, pk):
    return HttpResponse(f"Update profile: {pk}")

def profile_delete(request, pk):
    return HttpResponse(f"Delete profile: {pk}")
