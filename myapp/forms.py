from django import forms
from .models import Event, Stall


class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = [
            'name', 'location', 'date', 'start_time',
            'end_time', 'purpose', 'club', 'faculty_incharge'
        ]
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'start_time': forms.TimeInput(attrs={'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'type': 'time'}),
        }


class StallForm(forms.ModelForm):
    class Meta:
        model = Stall
        fields = ['name', 'location', 'date', 'club', 'mou_pdf']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
        }

    def clean_mou_pdf(self):
        file = self.cleaned_data.get('mou_pdf')
        if not file:
            raise forms.ValidationError("MOU PDF is required.")
        if not file.name.lower().endswith('.pdf'):
            raise forms.ValidationError("Only PDF files are allowed.")
        return file
    

