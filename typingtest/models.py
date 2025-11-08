from django.db import models
from django.utils import timezone

class TestResult(models.Model):
    DIFFICULTY_CHOICES = [
        ('easy', 'Easy'),
        ('medium', 'Medium'),
        ('hard', 'Hard'),
        ('expert', 'Expert'),
    ]
    
    TIME_CHOICES = [
        (15, '15 seconds'),
        (30, '30 seconds'),
        (60, '60 seconds'),
    ]
    
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES)
    time_limit = models.IntegerField(choices=TIME_CHOICES)
    wpm = models.FloatField()
    accuracy = models.FloatField()
    total_words = models.IntegerField()
    correct_words = models.IntegerField()
    incorrect_words = models.IntegerField()
    total_characters = models.IntegerField()
    correct_characters = models.IntegerField()
    ai_feedback = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.difficulty} - {self.wpm} WPM - {self.created_at.strftime('%Y-%m-%d %H:%M')}"