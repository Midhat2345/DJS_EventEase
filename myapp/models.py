from django.db import models
from django.contrib.auth.models import User

class Event(models.Model):
    LOC_CHOICES = [
        ('seminar_hall', 'Seminar Hall'),
        ('dl_lab', 'DL Lab'),
        ('ml_lab', 'ML Lab'),
        ('class_42', 'Class 42'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    location = models.CharField(max_length=100, choices=LOC_CHOICES)
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    club = models.CharField(max_length=100, default="Default Club")
    # purpose removed
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f'{self.name} | {self.user}'