from django.contrib import admin

from .models import CallbackTicket, Correction, Farmer, Query, Reminder


@admin.register(Query)
class QueryAdmin(admin.ModelAdmin):
    list_display = ("timestamp", "language", "intent", "status", "confidence", "transcript")
    list_filter = ("intent", "language", "status")


@admin.register(CallbackTicket)
class CallbackAdmin(admin.ModelAdmin):
    list_display = ("phone_number", "status", "reason", "due_by")
    list_filter = ("status",)


admin.site.register(Farmer)
admin.site.register(Reminder)
admin.site.register(Correction)
