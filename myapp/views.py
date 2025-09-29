from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Event
from .forms import EventForm

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.decorators import login_required

# Create your views here.
#function based view n class based view - we'll use function based view
# def index(request):
#     return render(request, 'myapp/index.html',{
#         'events': Event.objects.all()
#     })

# def book_event(request):
    # if request.method == 'POST':
    #     form = EventForm(request.POST)
    #     if form.is_valid():
    #         form.save()
    #         messages.success(request, "Event booked successfully!")
    #         return redirect('book_event')
    #     else:
    #         messages.error(request, "Please fix the errors below.")
    # else:
    #     form = EventForm()
    # return render(request, 'myapp/book_event.html', {'form': form})


def _add_bootstrap_classes(form):
    """
    Helper: add bootstrap 'form-control' or 'form-select' to widgets.
    """
    for name, field in form.fields.items():
        w = field.widget
        existing = w.attrs.get('class', '')
        w.attrs['class'] = (existing + ' form-control').strip()


def home(request):
    """
    Combined login + signup page. If already authenticated, go to index.
    Handles login + signup in one page.
    """
    if request.user.is_authenticated:
        return redirect('index')

    login_form = AuthenticationForm(request)
    signup_form = UserCreationForm()

    _add_bootstrap_classes(login_form)
    _add_bootstrap_classes(signup_form)

    if request.method == 'POST':
        # LOGIN SUBMISSION
        if 'login_submit' in request.POST:
            login_form = AuthenticationForm(request, data=request.POST)
            _add_bootstrap_classes(login_form)
            if login_form.is_valid():
                user = login_form.get_user()
                login(request, user)
                messages.success(request, f"Welcome back, {user.username}!")
                return redirect('index')
            else:
                messages.error(request, "Invalid username or password.")

        # SIGNUP SUBMISSION
        elif 'signup_submit' in request.POST:
            signup_form = UserCreationForm(request.POST)
            _add_bootstrap_classes(signup_form)
            if signup_form.is_valid():
                user = signup_form.save()
                username = signup_form.cleaned_data.get('username')
                raw_password = signup_form.cleaned_data.get('password1')
                user = authenticate(username=username, password=raw_password)
                if user:
                    login(request, user)
                    messages.success(request, "Account created and logged in.")
                    return redirect('index')
            else:
                messages.error(request, "Please correct the signup errors.")

    return render(request, 'myapp/home.html', {
        'login_form': login_form,
        'signup_form': signup_form,
    })


@login_required
def index(request):
    """
    Shows all events (or you can filter per user).
    """
    events = Event.objects.all()
    return render(request, 'myapp/index.html', {'events': events})


@login_required
def book_event(request):
    """
    Handles event booking form + shows table of events booked by current user.
    """
    if request.method == 'POST':
        form = EventForm(request.POST)
        _add_bootstrap_classes(form)
        if form.is_valid():
            event = form.save(commit=False)
            event.user = request.user  # save which user booked this event
            event.save()
            messages.success(request, "Event booked successfully!")
            return redirect('book_event')
        else:
            messages.error(request, "Please fix the errors below.")
    else:
        form = EventForm()
        _add_bootstrap_classes(form)

    user_events = Event.objects.filter(user=request.user)

    return render(request, 'myapp/book_event.html', {
        'form': form,
        'user_events': user_events
    })


@login_required
def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('home')