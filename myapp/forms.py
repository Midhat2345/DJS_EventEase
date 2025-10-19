from django import forms
from .models import Event,Stall

class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        exclude = ['user']
        fields = ['name', 'location', 'date', 'start_time', 'end_time', 'club', 'user']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Event name'}),
            'location': forms.Select(attrs={'class': 'form-select'}),
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'start_time': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            'end_time': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            'club': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Organizing club'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        date = cleaned_data.get("date")
        location = cleaned_data.get("location")
        start_time = cleaned_data.get("start_time")
        end_time = cleaned_data.get("end_time")

        if start_time and end_time and start_time >= end_time:
            raise forms.ValidationError("End time must be later than start time.")

        # Conflict checking
        from .models import Event
        if date and location and start_time and end_time:
            conflicts = Event.objects.filter(
                date=date,
                location=location,
                start_time__lt=end_time,
                end_time__gt=start_time
            )
            if conflicts.exists():
                raise forms.ValidationError("This venue is already booked for the selected time.")

        return cleaned_data
class StallForm(forms.ModelForm):
    class Meta:
        model = Stall
        fields = ['location', 'date', 'club', 'mou']
