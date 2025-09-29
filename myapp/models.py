from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User

class Event(models.Model):
    LOC_CHOICES=[
        ('seminar_hall', 'Seminar Hall'),
        ('dl_lab', 'DL Lab'),
        ('ml_lab', 'ML Lab'),
        ('class_42', 'Class 42'),
    ]
    name = models.CharField(max_length=100)
    location = models.CharField(max_length=100, choices=LOC_CHOICES)
    date = models.DateField()
    time = models.TimeField()
    club = models.CharField(max_length=100, default="Default Club")
    created_at = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    def __str__(self):
        return f"{self.name} at {self.location}"

