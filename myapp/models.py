from django.db import models
from django.contrib.auth.models import User

class Event(models.Model):
    name = models.CharField(max_length=100)
    location = models.CharField(max_length=100)
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    purpose = models.CharField(max_length=200)
    club = models.CharField(max_length=100)
    faculty_incharge = models.CharField(max_length=100, null=True, blank=True)  # ✅ important!
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)  # ✅ important!
    report = models.FileField(upload_to='reports/', null=True, blank=True)
    mou_pdf = models.FileField(upload_to='mou_pdfs/', blank=True, null=True)

    def __str__(self):
        return f"{self.name} ({self.date})"


class Stall(models.Model):
    name = models.CharField(max_length=100)
    location = models.CharField(max_length=100)
    date = models.DateField()
    club = models.CharField(max_length=100)
    mou_pdf = models.FileField(upload_to='mou_pdfs/', null=True, blank=True)  # ✅ important!
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)  # ✅ important!

    def __str__(self):
        return f"{self.name} ({self.date})"
