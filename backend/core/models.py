from datetime import timedelta

from django.db import models
from django.utils import timezone

LANGUAGES = [("ta", "Tamil"), ("mr", "Marathi"), ("hi", "Hindi"), ("bho", "Bhojpuri"), ("en", "English")]
INTENTS = [
    ("disease", "Crop disease"),
    ("price", "Mandi price"),
    ("weather", "Weather"),
    ("reminder", "Reminder"),
    ("unclear", "Unclear"),
]


class Farmer(models.Model):
    device_id = models.CharField(max_length=64, unique=True)
    language = models.CharField(max_length=4, choices=LANGUAGES, default="ta")
    district = models.CharField(max_length=40, blank=True, default="")
    phone_number = models.CharField(max_length=16, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Farmer {self.device_id[:8]} ({self.language})"


class Query(models.Model):
    farmer = models.ForeignKey(Farmer, null=True, blank=True, on_delete=models.SET_NULL, related_name="queries")
    transcript = models.TextField(blank=True, default="")
    confidence = models.FloatField(default=1.0)
    intent = models.CharField(max_length=10, choices=INTENTS, default="unclear")
    answer = models.TextField(blank=True, default="")
    language = models.CharField(max_length=4, choices=LANGUAGES, default="ta")
    status = models.CharField(max_length=20, default="answered")
    safety_alert = models.BooleanField(default=False)
    photo = models.FileField(upload_to="photos/%Y/%m/", null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-timestamp"]
        verbose_name_plural = "queries"

    def __str__(self):
        return f"[{self.intent}] {self.transcript[:40]}"


class Reminder(models.Model):
    STATUS = [("pending", "Pending"), ("done", "Done"), ("cancelled", "Cancelled")]
    farmer = models.ForeignKey(Farmer, null=True, blank=True, on_delete=models.CASCADE, related_name="reminders")
    task = models.CharField(max_length=200)
    due_at = models.DateTimeField()
    status = models.CharField(max_length=10, choices=STATUS, default="pending")
    language = models.CharField(max_length=4, choices=LANGUAGES, default="ta")
    source_query = models.ForeignKey(Query, null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["due_at"]

    def __str__(self):
        return f"{self.task} @ {self.due_at:%d-%m %H:%M}"


def two_hours_from_now():
    return timezone.now() + timedelta(hours=2)


class CallbackTicket(models.Model):
    STATUS = [("open", "Open"), ("called", "Called"), ("closed", "Closed")]
    farmer = models.ForeignKey(Farmer, null=True, blank=True, on_delete=models.SET_NULL, related_name="callbacks")
    phone_number = models.CharField(max_length=16)
    status = models.CharField(max_length=10, choices=STATUS, default="open")
    reason = models.CharField(max_length=40, default="unclear")
    note = models.TextField(blank=True, default="")
    query = models.ForeignKey(Query, null=True, blank=True, on_delete=models.SET_NULL)
    reminder = models.ForeignKey(Reminder, null=True, blank=True, on_delete=models.SET_NULL)
    due_by = models.DateTimeField(default=two_hours_from_now)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["due_by"]

    def __str__(self):
        return f"Call {self.phone_number} by {self.due_by:%d-%m %H:%M} ({self.status})"


class Correction(models.Model):
    phrase = models.TextField()
    normalized_phrase = models.TextField(db_index=True, blank=True, default="")
    wrong_intent = models.CharField(max_length=10, choices=INTENTS)
    correct_intent = models.CharField(max_length=10, choices=INTENTS)
    language = models.CharField(max_length=4, choices=LANGUAGES, default="ta")
    farmer = models.ForeignKey(Farmer, null=True, blank=True, on_delete=models.SET_NULL)
    query = models.ForeignKey(Query, null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        from .services.text import normalize

        self.normalized_phrase = normalize(self.phrase)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"'{self.phrase[:30]}' {self.wrong_intent} -> {self.correct_intent}"
