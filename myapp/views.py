from django.contrib import messages
from .forms import EventForm
from django.shortcuts import render, redirect, get_object_or_404
from .models import Event, Stall
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.decorators import login_required
from django.core.serializers import serialize
from django.http import JsonResponse
from datetime import datetime, timedelta

# -----------------------------
# INDEX / HOME
# -----------------------------
@login_required
def index(request):
    q = request.GET.get("q")
    all_events = Event.objects.all().order_by("date", "start_time")

    searched_events = []
    other_events = all_events

    if q:
        searched_events = all_events.filter(date__icontains=q).order_by("start_time")
        other_events = all_events.exclude(id__in=searched_events)

    return render(request, "myapp/index.html", {
        "searched_events": searched_events,
        "events": other_events,
        "is_superuser": request.user.is_superuser,
    })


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


# -----------------------------
# DAY VIEW (EVENTS + STALLS)
# -----------------------------
@login_required
def day_view(request, date_str):
    try:
        date_obj = datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        date_obj = None

    # -----------------------------
    # EVENTS
    # -----------------------------
    events = Event.objects.filter(date=date_obj) if date_obj else []
    time_slots = [f"{h:02d}:00" for h in range(8, 19)]
    event_locations = [
        'Seminar_Hall', 'Conference_Room', 'Library_Seminar_Hall', 'Canteen'
    ]

    booked_map = {}
    for loc in event_locations:
        for slot in time_slots:
            booked_map[f"{loc}_{slot}"] = type('obj', (object,), {'booked': False})

    for event in events:
        start_hour = event.start_time.hour
        end_hour = event.end_time.hour
        loc_name = event.location
        for h in range(start_hour, end_hour):
            key = f"{loc_name}_{h:02d}:00"
            booked_map[key] = type('obj', (object,), {
                'booked': True,
                'id': event.id,
                'name': event.name,
                'description': getattr(event, 'description', '')
            })

    # -----------------------------
    # STALLS
    # -----------------------------
    stalls = Stall.objects.filter(date=date_obj) if date_obj else []
    stall_locations = [
        'Lobby_Ground', 'Lobby_2nd_Floor', 'Lobby_3rd_Floor',
        'Lobby_4th_Floor', 'Lobby_5th_Floor', 'Lobby_6th_Floor'
    ]

    stalled_map = {}
    for loc in stall_locations:
        for slot in time_slots:
            stalled_map[f"{loc}_{slot}"] = type('obj', (object,), {'booked': False})

    for stall in stalls:
        key = f"{stall.location}_{time_slots[0]}"
        stalled_map[key] = type('obj', (object,), {
            'booked': True,
            'name': stall.name
        })

    context = {
        "date": date_obj,
        "time_slots": time_slots,
        "locations": event_locations,
        "stall_locations": stall_locations,
        "booked_map": booked_map,
        "stalled_map": stalled_map,
        "is_superuser": request.user.is_superuser
    }

    return render(request, "myapp/day_view.html", context)


# -----------------------------
# CALENDAR VIEW
# -----------------------------
def calendar_view(request):
    return render(request, 'myapp/calendar.html')


# -----------------------------
# PROFILE
# -----------------------------
@login_required
def profile(request):
    my_events = Event.objects.filter(user=request.user).order_by('date', 'start_time')
    return render(request, "myapp/profile.html", {
        "my_events": my_events,
        "user": request.user,
        "is_superuser": request.user.is_superuser,
    })


# -----------------------------
# EDIT / DELETE EVENTS
# -----------------------------
@login_required
def edit_event(request, event_id):
    if request.user.is_superuser:
        event = get_object_or_404(Event, id=event_id)
    else:
        event = get_object_or_404(Event, id=event_id, user=request.user)

    if request.method == "POST":
        form = EventForm(request.POST, instance=event)
        if form.is_valid():
            form.save()
            messages.success(request, f"Event '{form.cleaned_data['name']}' updated successfully!")
            return redirect('index') if request.user.is_superuser else redirect('profile')
    else:
        form = EventForm(instance=event)

    return render(request, "myapp/edit_event.html", {"form": form, "event": event})


@login_required
def delete_event(request, event_id):
    if request.user.is_superuser:
        event = get_object_or_404(Event, id=event_id)
    else:
        event = get_object_or_404(Event, id=event_id, user=request.user)

    event.delete()
    messages.success(request, f"Event '{event.name}' deleted successfully!")
    return redirect('index') if request.user.is_superuser else redirect('profile')


# -----------------------------
# BOOK EVENT
# -----------------------------
@login_required
def book_event(request):
    form = EventForm(request.POST or None)

    if request.method == "POST":
        if form.is_valid():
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
                new_event = form.save(commit=False)
                new_event.user = request.user
                new_event.save()
                messages.success(request, f"'{form.cleaned_data['name']}' booked successfully!")
                return redirect('book_event')

    return render(request, "myapp/book_event.html", {"form": form, "is_superuser": request.user.is_superuser})


# -----------------------------
# LOGOUT
# -----------------------------
@login_required
def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('home')


# -----------------------------
# HOME (LOGIN + SIGNUP)
# -----------------------------
def _add_bootstrap_classes(form):
    for name, field in form.fields.items():
        w = field.widget
        existing = w.attrs.get('class', '')
        w.attrs['class'] = (existing + ' form-control').strip()


def home(request):
    if request.user.is_authenticated:
        return redirect('index')

    login_form = AuthenticationForm(request)
    signup_form = UserCreationForm()
    _add_bootstrap_classes(login_form)
    _add_bootstrap_classes(signup_form)

    if request.method == 'POST':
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
