from rest_framework import serializers

from core.models import CallbackTicket, Correction, Query, Reminder
from core.services import reminders


class ReminderSerializer(serializers.ModelSerializer):
    date_text = serializers.SerializerMethodField()
    time_text = serializers.SerializerMethodField()

    class Meta:
        model = Reminder
        fields = ("id", "task", "due_at", "date_text", "time_text", "status", "language", "created_at")

    def get_date_text(self, obj):
        return reminders.format_due(obj.due_at, obj.language)[0]

    def get_time_text(self, obj):
        return reminders.format_due(obj.due_at, obj.language)[1]


class CallbackTicketSerializer(serializers.ModelSerializer):
    class Meta:
        model = CallbackTicket
        fields = ("id", "phone_number", "status", "reason", "note", "query", "reminder", "due_by", "created_at")


class CorrectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Correction
        fields = ("id", "phrase", "normalized_phrase", "wrong_intent", "correct_intent", "language", "query", "created_at")


class QuerySerializer(serializers.ModelSerializer):
    class Meta:
        model = Query
        fields = ("id", "transcript", "confidence", "intent", "answer", "language", "status", "safety_alert", "timestamp")
