from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Event
from .forms import EventForm
from django.shortcuts import render, redirect
from django.shortcuts import render
from .models import Event
from datetime import datetime
from .forms import EventForm
from .models import Event
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.decorators import login_required

# Create your views here.
#function based view n class based view - we'll use function based view
@login_required
def index(request):
    q = request.GET.get("q")  # search param
    all_events = Event.objects.all().order_by("date", "start_time")

    searched_events = []
    other_events = all_events

    if q:
        # Don't parse as date, just use string matching
        searched_events = all_events.filter(date__icontains=q).order_by("start_time")
        other_events = all_events.exclude(id__in=searched_events)

    return render(request, "myapp/index.html", {
        "searched_events": searched_events,
        "events": other_events,
    })
from django.core.serializers import serialize
from django.http import JsonResponse
from .models import Event

def event_data(request):
    events = Event.objects.all().values("name", "date", "start_time", "end_time", "location")
    data = []
    for e in events:
        data.append({
            "title": f"{e['name']} ({e['location']})",
            "start": f"{e['date']}T{e['start_time']}",
            "end": f"{e['date']}T{e['end_time']}",
        })
    return JsonResponse(data, safe=False)
from django.shortcuts import render
from .models import Event
from datetime import datetime, timedelta
def day_view(request, date_str):
    from datetime import datetime

    try:
        date_obj = datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        date_obj = None

    events = Event.objects.filter(date=date_obj) if date_obj else []

    # Time slots from 8:00 to 18:00
    time_slots = [f"{h:02d}:00" for h in range(8, 19)]

    # Convert all locations to string (avoid mismatches)
    locations = list(Event.objects.values_list("location", flat=True).distinct())
    locations = [str(loc).strip() for loc in locations]

    # Initialize map (vacant)
    booked_map = {}
    for location in locations:
        for slot in time_slots:
            booked_map[f"{location}_{slot}"] = {
                "booked": False,
                "color": "white",
                "name": ""
            }

    # Mark booked slots
    for event in events:
        # Handle location field properly (if it's a ForeignKey or string)
        loc_name = str(event.location).strip()
        start_hour = event.start_time.hour
        end_hour = event.end_time.hour

        for h in range(start_hour, end_hour):
            key = f"{loc_name}_{h:02d}:00"
            booked_map[key] = {
                "booked": True,
                "color": getattr(event, "color", "#ff9999"),
                "name": event.name
            }

    context = {
        "date": date_obj,
        "locations": locations,
        "time_slots": time_slots,
        "booked_map": booked_map,
    }
    return render(request, "myapp/day_view.html", context)


def calendar_view(request):
    # Your calendar logic
    return render(request, 'myapp/calendar.html')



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

from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Event
from .forms import EventForm

@login_required
def profile(request):
    # Get events booked by the logged-in user
    my_events = Event.objects.filter(user=request.user).order_by('date', 'start_time')
    return render(request, "myapp/profile.html", {
        "user": request.user,
        "my_events": my_events,
    })


@login_required
def edit_event(request, event_id):
    event = get_object_or_404(Event, id=event_id, user=request.user)  # ensure user owns it
    if request.method == "POST":
        form = EventForm(request.POST, instance=event)
        if form.is_valid():
            form.save()
            messages.success(request, f"Event '{form.cleaned_data['name']}' updated successfully!")
            return redirect('profile')
    else:
        form = EventForm(instance=event)
    return render(request, "myapp/edit_event.html", {"form": form, "event": event})


@login_required
def delete_event(request, event_id):
    event = get_object_or_404(Event, id=event_id, user=request.user)  # ensure user owns it
    event.delete()
    messages.success(request, f"Event '{event.name}' deleted successfully!")
    return redirect('profile')



@login_required
def event_list(request):
    events = list(Event.objects.all().order_by('date', 'start_time'))
    
    conflict_messages = []

    # Detect conflicts
    for i, event in enumerate(events):
        event_start = datetime.combine(event.date, event.start_time)
        event_end = datetime.combine(event.date, event.end_time)
        for j, other in enumerate(events):
            if i == j:
                continue
            other_start = datetime.combine(other.date, other.start_time)
            other_end = datetime.combine(other.date, other.end_time)
            if event_start < other_end and event_end > other_start:
                conflict_messages.append(f'Event "{event.name}" conflicts with "{other.name}" on {event.date}.')
                break  # report only once per event

    context = {
        "events": events,
        "conflict_messages": conflict_messages,
    }
    return render(request, "myapp/book_event.html", context)
from datetime import datetime
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Event
from .forms import EventForm

@login_required
def book_event(request):
    form = EventForm(request.POST or None)

    if request.method == "POST":
        if form.is_valid():
            # Check for conflicts
            date = form.cleaned_data['date']
            start_time = form.cleaned_data['start_time']
            end_time = form.cleaned_data['end_time']

            start_dt = datetime.combine(date, start_time)
            end_dt = datetime.combine(date, end_time)
            conflict_found = False

            existing_events = Event.objects.filter(date=date)
            for event in existing_events:
                event_start = datetime.combine(event.date, event.start_time)
                event_end = datetime.combine(event.date, event.end_time)
                # Allow different locations at same time
                if start_dt < event_end and end_dt > event_start and event.location == form.cleaned_data['location']:
                    conflict_found = True
                    error_msg = (
                        f"Booking Conflict: Your event overlaps with {event.name} "
                        f"scheduled from {event.start_time.strftime('%I:%M %p')} to "
                        f"{event.end_time.strftime('%I:%M %p')} at the same location."
                    )
                    form.add_error(None, error_msg)
                    break

            if not conflict_found:
                # Assign the logged-in user before saving
                new_event = form.save(commit=False)
                new_event.user = request.user
                new_event.save()

                messages.success(request, f"'{form.cleaned_data['name']}' booked successfully!")
                return redirect('book_event')

    return render(request, "myapp/book_event.html", {"form": form})

@login_required
def profile(request):
    my_events = Event.objects.filter(user=request.user).order_by('date', 'start_time')
    return render(request, "myapp/profile.html", {"my_events": my_events, "user": request.user})


@login_required
def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('home')