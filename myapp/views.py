from django.contrib import messages
from .forms import EventForm, StallForm
from django.shortcuts import render, redirect, get_object_or_404
from .models import Event, Stall
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from datetime import datetime
from datetime import date
from django.db.models import Q

@login_required
def index(request):
    user= request.user
    today = date.today()

    q = request.GET.get("q")
    all_events = Event.objects.all().order_by("date", "start_time")

    past_events= Event.objects.filter(user=user, date__lt=today)

    no_report = past_events.filter(Q(report__isnull=True) | Q(report=""))
    has_report = past_events.exclude(Q(report__isnull=True) | Q(report=""))

    ordered_past_events = list(no_report) + list(has_report)

    searched_events = []
    other_events = all_events

    if q:
        searched_events = all_events.filter(date__icontains=q).order_by("start_time")
        other_events = all_events.exclude(id__in=searched_events)

    return render(request, "myapp/index.html", {
        "searched_events": searched_events,
        "events": other_events,
        "past_events": ordered_past_events,
        "is_superuser": request.user.is_superuser,
    })

#upload rep
@login_required
def upload_report(request, event_id):
    event = get_object_or_404(Event, id=event_id, user=request.user)
    if request.method == 'POST' and 'report' in request.FILES:
        event.report = request.FILES['report']
        event.save()
        messages.success(request, f"Report uploaded for event '{event.name}'.")
    return redirect('index')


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

@login_required
def day_view(request, date_str):
    try:
        date_obj = datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        date_obj = None

    events = Event.objects.filter(date=date_obj) if date_obj else []
    time_slots = [f"{h:02d}:00" for h in range(8, 19)]
    event_locations = ['Seminar_Hall', 'Conference_Room', 'Library_Seminar_Hall', 'Canteen',
                       'Staff_Lounge_3rd_Floor','Staff_Lounge_6th_Floor','CR_61','CR_62',
                       'CR_63','CR_64','CR_65','CR_66','6_Floor_Computer_Lab 1','6_Floor_Computer_Lab 2',
                       '6_Floor_Computer_Lab 3','6_Floor_Computer_Lab 4','6_Floor_Computer_Lab 5',
                       '6_Floor_Computer_Lab 6','6_Floor_IT_Lab 1','6_Floor_IT_Lab 2','6_Floor_IT_Lab 3',
                       '6_Floor_IT_Lab 4','CR_51','CR_52','CR_53','CR_54','CR_55','5_Floor_CSEDS_Lab 1',
                       '5_Floor_CSEDS_Lab 2','5_Floor_CSEDS_Lab 3','5_Floor_CSEDS_Lab 4','5_Floor_EXTC_Lab 1',
                       '5_Floor_EXTC_Lab 2','5_Floor_EXTC_Lab 3','5_Floor_EXTC_Lab 4','CR_41','CR_42','CR_43','CR_44','CR_45',
                       'CR_47','CR_48','4_Floor_AIML_Lab 1','4_Floor_AIML_Lab 2','4_Floor_EXTC_Lab 1','4_Floor_EXTC_Lab 2',
                       '4_Floor_MECH_Lab 1','4_Floor_MECH_Lab 2','4_Floor_MECH_Lab 3','CR_31','CR_32','CR_33','CR_34',
                       '3_Floor_MECH_Lab 1','3_Floor_MECH_Lab 2','3_Floor_MECH_Lab 3','3_Floor_AIDS_Lab 1',
                       '3_Floor_ICB_Lab 1','3_Floor_ICB_Lab 2','3_Floor_FE_Lab 1','3_Floor_FE_Lab 2',
                       'CR_21','CR_22','CR_23','CR_24','CR_25','CR_26','CR_27','Physics Lab','Chemistry Lab',
                       'CC 1 Lab', 'Language Lab','Engineering_Graphics Lab','Computational Engineering Lab','MMM Lab']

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
                'club': event.club,
                'purpose': event.purpose
            })

    stalls = Stall.objects.filter(date=date_obj) if date_obj else []
    stall_locations = [
        'Lobby_Ground', 'Lobby_2nd_Floor', 'Lobby_3rd_Floor',
        'Lobby_4th_Floor', 'Lobby_5th_Floor', 'Lobby_6th_Floor'
    ]

    # Map keys directly to the location and booked status for template
    stalls_status = []
    for loc in stall_locations:
        stall_obj = Stall.objects.filter(date=date_obj, location=loc).first()
        if stall_obj:
            stalls_status.append({
                'location': loc,
                'booked': True,
                'id': stall_obj.id,
                'name': stall_obj.name,
                'club': stall_obj.club
            })
        else:
            stalls_status.append({
                'location': loc,
                'booked': False
            })


    context = {
        "date": date_obj,
        "time_slots": time_slots,
        "locations": event_locations,
        "stall_locations": stall_locations,
        "booked_map": booked_map,
        "stalls_status": stalls_status,
        "is_superuser": request.user.is_superuser
    }

    return render(request, "myapp/day_view.html", context)

def calendar_view(request):
    return render(request, 'myapp/calendar.html')

from django.contrib.auth.decorators import login_required
from .models import Event, Stall

@login_required
def profile(request):
    q = request.GET.get("q", "")
    my_events = Event.objects.filter(user=request.user).order_by("date", "start_time")
    my_stalls = Stall.objects.filter(user=request.user).order_by("date")

    if q:
        my_events = my_events.filter(date__icontains=q)
        my_stalls = my_stalls.filter(date__icontains=q)

    return render(request, "myapp/profile.html", {
        "my_events": my_events,
        "my_stalls": my_stalls,
        "is_superuser": request.user.is_superuser,
        "q": q,
    })

@login_required
def edit_event(request, event_id):
    venue_locations = ['Seminar_Hall', 'Conference_Room', 'Library_Seminar_Hall', 'Canteen',
                       'Staff_Lounge_3rd_Floor','Staff_Lounge_6th_Floor','CR_61','CR_62',
                       'CR_63','CR_64','CR_65','CR_66','6_Floor_Computer_Lab 1','6_Floor_Computer_Lab 2',
                       '6_Floor_Computer_Lab 3','6_Floor_Computer_Lab 4','6_Floor_Computer_Lab 5',
                       '6_Floor_Computer_Lab 6','6_Floor_IT_Lab 1','6_Floor_IT_Lab 2','6_Floor_IT_Lab 3',
                       '6_Floor_IT_Lab 4','CR_51','CR_52','CR_53','CR_54','CR_55','5_Floor_CSEDS_Lab 1',
                       '5_Floor_CSEDS_Lab 2','5_Floor_CSEDS_Lab 3','5_Floor_CSEDS_Lab 4','5_Floor_EXTC_Lab 1',
                       '5_Floor_EXTC_Lab 2','5_Floor_EXTC_Lab 3','5_Floor_EXTC_Lab 4','CR_41','CR_42','CR_43','CR_44','CR_45',
                       'CR_47','CR_48','4_Floor_AIML_Lab 1','4_Floor_AIML_Lab 2','4_Floor_EXTC_Lab 1','4_Floor_EXTC_Lab 2',
                       '4_Floor_MECH_Lab 1','4_Floor_MECH_Lab 2','4_Floor_MECH_Lab 3','CR_31','CR_32','CR_33','CR_34',
                       '3_Floor_MECH_Lab 1','3_Floor_MECH_Lab 2','3_Floor_MECH_Lab 3','3_Floor_AIDS_Lab 1',
                       '3_Floor_ICB_Lab 1','3_Floor_ICB_Lab 2','3_Floor_FE_Lab 1','3_Floor_FE_Lab 2',
                       'CR_21','CR_22','CR_23','CR_24','CR_25','CR_26','CR_27','Physics Lab','Chemistry Lab',
                       'CC 1 Lab', 'Language Lab','Engineering_Graphics Lab','Computational Engineering Lab','MMM Lab']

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
            messages.error(request, 'Please correct the errors in the event form.')
    else:
        form = EventForm(instance=event)

    # Prefill values from GET params (if present). Otherwise use event fields.
    date_prefill = request.GET.get('date')
    time_prefill = request.GET.get('time')  # expected like "10:00" or "10:00-11:00"
    start_time_prefill = None
    end_time_prefill = None

    if date_prefill:
        # keep as string "YYYY-MM-DD" for template value attribute
        try:
            # validate & normalize
            _ = datetime.strptime(date_prefill, "%Y-%m-%d").date()
        except Exception:
            date_prefill = None

    if time_prefill:
        # handle "HH:MM" or "HH:MM-HH:MM"
        if '-' in time_prefill:
            s, e = time_prefill.split('-', 1)
            start_time_prefill = s.strip()
            end_time_prefill = e.strip()
        else:
            # only start time present -> compute end time = start + 1 hour
            try:
                h, m = map(int, time_prefill.split(':'))
                start_dt = datetime(2000, 1, 1, h, m)
                end_dt = start_dt + timedelta(hours=1)
                start_time_prefill = f"{start_dt.hour:02d}:{start_dt.minute:02d}"
                end_time_prefill = f"{end_dt.hour:02d}:{end_dt.minute:02d}"
            except Exception:
                start_time_prefill = None
                end_time_prefill = None

    # If GET params not provided, fallback to event values (format time/date for input)
    if not date_prefill:
        date_prefill = event.date.isoformat() if event.date else ''
    if not start_time_prefill:
        start_time_prefill = event.start_time.strftime("%H:%M") if getattr(event, 'start_time', None) else ''
    if not end_time_prefill:
        end_time_prefill = event.end_time.strftime("%H:%M") if getattr(event, 'end_time', None) else ''

    return render(request, "myapp/edit_event.html", {
        "form": form, 
        "event": event,
        "venue_locations": venue_locations,
        "date_prefill": date_prefill,
        "start_time_prefill": start_time_prefill,
        "end_time_prefill": end_time_prefill,})


@login_required
def delete_event(request, event_id):
    if request.user.is_superuser:
        event = get_object_or_404(Event, id=event_id)
    else:
        event = get_object_or_404(Event, id=event_id, user=request.user)

    event.delete()
    messages.success(request, f"Event '{event.name}' deleted successfully!")
    return redirect('index') if request.user.is_superuser else redirect('profile')

# edit n del for stall 
@login_required
def edit_stall(request, stall_id):
    stall_locations = [
        "Lobby_Ground", "Lobby_2nd_Floor", "Lobby_3rd_Floor",
        "Lobby_4th_Floor", "Lobby_5th_Floor", "Lobby_6th_Floor"
    ]

    if request.user.is_superuser:
        stall = get_object_or_404(Stall, id=stall_id)
    else:
        stall = get_object_or_404(Stall, id=stall_id, user=request.user)

    if request.method == "POST":
        form = StallForm(request.POST, request.FILES, instance=stall)
        if form.is_valid():
            updated_stall = form.save(commit=False)

            # If a new MOU is uploaded → replace it
            if 'mou' in request.FILES:
                if stall.mou and stall.mou.name != request.FILES['mou'].name:
                    stall.mou.delete(save=False)  # delete old file from storage
                updated_stall.mou = request.FILES['mou']

            # If no new file → keep existing one
            updated_stall.save()

            messages.success(request, f"Stall '{form.cleaned_data['name']}' updated successfully!")
            return redirect('index') if request.user.is_superuser else redirect('profile')
        else:
            messages.error(request, "Please correct the errors in the stall form.")
    else:
        form = StallForm(instance=stall)

    # Prefill values from GET params (if present). Otherwise use event fields.
    date_prefill = request.GET.get('date')
    if date_prefill:
        # keep as string "YYYY-MM-DD" for template value attribute
        try:
            # validate & normalize
            _ = datetime.strptime(date_prefill, "%Y-%m-%d").date()
        except Exception:
            date_prefill = None
    if not date_prefill:
        date_prefill = stall.date.isoformat() if stall.date else ''

    return render(request, "myapp/edit_stall.html", {
        "form": form, 
        "stall": stall,
        "stall_locations": stall_locations,
        "date_prefill": date_prefill,})

@login_required
def delete_stall(request, stall_id):
    if request.user.is_superuser:
        stall = get_object_or_404(Stall, id=stall_id)
    else:
        stall = get_object_or_404(Stall, id=stall_id, user=request.user)

    stall.delete()
    messages.success(request, f"Stall '{stall.name}' deleted successfully!")
    return redirect('index') if request.user.is_superuser else redirect('profile')

@login_required
def book_event(request):
    venue_locations = ['Seminar_Hall', 'Conference_Room', 'Library_Seminar_Hall', 'Canteen',
                       'Staff_Lounge_3rd_Floor','Staff_Lounge_6th_Floor','CR_61','CR_62',
                       'CR_63','CR_64','CR_65','CR_66','6_Floor_Computer_Lab 1','6_Floor_Computer_Lab 2',
                       '6_Floor_Computer_Lab 3','6_Floor_Computer_Lab 4','6_Floor_Computer_Lab 5',
                       '6_Floor_Computer_Lab 6','6_Floor_IT_Lab 1','6_Floor_IT_Lab 2','6_Floor_IT_Lab 3',
                       '6_Floor_IT_Lab 4','CR_51','CR_52','CR_53','CR_54','CR_55','5_Floor_CSEDS_Lab 1',
                       '5_Floor_CSEDS_Lab 2','5_Floor_CSEDS_Lab 3','5_Floor_CSEDS_Lab 4','5_Floor_EXTC_Lab 1',
                       '5_Floor_EXTC_Lab 2','5_Floor_EXTC_Lab 3','5_Floor_EXTC_Lab 4','CR_41','CR_42','CR_43','CR_44','CR_45',
                       'CR_47','CR_48','4_Floor_AIML_Lab 1','4_Floor_AIML_Lab 2','4_Floor_EXTC_Lab 1','4_Floor_EXTC_Lab 2',
                       '4_Floor_MECH_Lab 1','4_Floor_MECH_Lab 2','4_Floor_MECH_Lab 3','CR_31','CR_32','CR_33','CR_34',
                       '3_Floor_MECH_Lab 1','3_Floor_MECH_Lab 2','3_Floor_MECH_Lab 3','3_Floor_AIDS_Lab 1',
                       '3_Floor_ICB_Lab 1','3_Floor_ICB_Lab 2','3_Floor_FE_Lab 1','3_Floor_FE_Lab 2',
                       'CR_21','CR_22','CR_23','CR_24','CR_25','CR_26','CR_27','Physics Lab','Chemistry Lab',
                       'CC 1 Lab', 'Language Lab','Engineering_Graphics Lab','Computational Engineering Lab','MMM Lab']
    stall_locations = [
        "Lobby_Ground", "Lobby_2nd_Floor", "Lobby_3rd_Floor",
        "Lobby_4th_Floor", "Lobby_5th_Floor", "Lobby_6th_Floor"
    ]

    if request.method == 'POST':
        booking_type = request.POST.get('booking_type')

        if booking_type == 'venue':
            form = EventForm(request.POST)
            if form.is_valid():
                date = form.cleaned_data['date']
                location = form.cleaned_data['location']
                start_time = form.cleaned_data['start_time']
                end_time = form.cleaned_data['end_time']
                conflicts = Event.objects.filter(
                    date=date,
                    location=location,
                    start_time__lt=end_time,
                    end_time__gt=start_time
                )

                if conflicts.exists():
                    messages.error(request, f"❌ Conflict: {location} is already booked for this time slot.")
                else:
                    event = form.save(commit=False)
                    event.user = request.user
                    event.save()
                    messages.success(request, "✅ Venue booked successfully!")
                    return redirect('index')
            else:
                messages.error(request, "Please correct the errors in the venue form.")

        elif booking_type == 'stall':
            form = StallForm(request.POST, request.FILES)
            if form.is_valid():
                date = form.cleaned_data['date']
                location = form.cleaned_data['location']

                # Conflict detection: same date + same location not allowed
                if Stall.objects.filter(date=date, location=location).exists():
                    messages.error(request, f"❌ Conflict: A stall at {location} is already booked for {date}.")
                else:
                    stall = form.save(commit=False)
                    stall.user = request.user

                    if 'mou_pdf' in request.FILES:
                        stall.mou= request.FILES['mou_pdf']

                    stall.save()
                    messages.success(request, "✅ Stall booked successfully!")
                    return redirect('index')
            else:
                print(form.errors)
                messages.error(request, "Please correct the errors in the stall form.")
    else:
        form = None

    return render(request, 'myapp/book_event.html', {
        'event_form': EventForm(),
        'stall_form': StallForm(),
        'venue_locations': venue_locations,
        'stall_locations': stall_locations,
    })
from django.shortcuts import get_object_or_404
from django.http import FileResponse, HttpResponse
from .models import Stall  # make sure this import exists

def view_mou(request, event_id):
    stall = get_object_or_404(Stall, id=event_id)
    if not stall.mou_pdf:
        return HttpResponse("MOU not uploaded.")
    return FileResponse(stall.mou_pdf.open("rb"), content_type="application/pdf")



@login_required
def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('home')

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
