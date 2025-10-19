from django.db import models
from django.contrib.auth.models import User

class Event(models.Model):
    LOC_CHOICES = [
        ('Seminar_Hall', 'Seminar Hall'),
        ('Conference_Room', 'Conference Room'),
        ('Library_Seminar_Hall', 'Library Seminar Hall'),
        ('Canteen', 'Canteen'),
        ('Lobby_Ground', 'Lobby- Ground'),
        ('Lobby_2nd_Floor', 'Lobby- 2nd Floor'),
        ('Lobby_3rd_Floor', 'Lobby- 3rd Floor'),
        ('Lobby_4th_Floor', 'Lobby- 4th Floor'),
        ('Lobby_5th_Floor', 'Lobby- 5th Floor'),
        ('Lobby_6th_Floor', 'Lobby- 6th Floor'),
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
class Stall(models.Model):
    name = models.CharField(max_length=100)
    location = models.CharField(max_length=100)
    date = models.DateField()
    club = models.CharField(max_length=100)
    mou = models.FileField(upload_to='mous/', blank=True, null=True)

    def __str__(self):
        return f'{self.name} | {self.user}'