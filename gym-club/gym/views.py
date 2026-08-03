from django.shortcuts import get_object_or_404, render, redirect
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt

from gym.forms import SignUpForm
from gym.models import GymMember

@csrf_exempt
def signup_view(request):
    if request.method == 'GET':
        signup_form = SignUpForm()
        return render(request, 'gym/signup.html',
                      context={'form': signup_form})

    elif request.method == 'POST':
        signup_form = SignUpForm(request.POST)

        if signup_form.is_valid():
            email = signup_form.cleaned_data['email']
            password = signup_form.cleaned_data['password']
            first_name = signup_form.cleaned_data['first_name']
            last_name = signup_form.cleaned_data['last_name']
            birthdate = signup_form.cleaned_data['birthdate']
            start_date = signup_form.cleaned_data['start_date']

            member = GymMember.objects.create(email=email, password=password,
                                              first_name=first_name, last_name=last_name,
                                              birthdate=birthdate, start_date=start_date)

            url = reverse('success', args=[member.id])
            return redirect(url)
        else:
            return render(request, 'gym/signup.html',
                          context={'form': signup_form,
                                   })


def home_view(request):
    return render(request, 'gym/home.html')


def success_view(request, pk: int):
    member = get_object_or_404(GymMember, pk=pk)
    return render(request, 'gym/success.html', {'member': member})