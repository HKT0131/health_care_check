from django.contrib import admin
from .models import Record, AuditLog

@admin.register(Record)
class RecordAdmin(admin.ModelAdmin):
    list_display = ('id','title','created_by','created_at','status')
    search_fields = ('title','transcription_text','soap_s','soap_o','soap_a','soap_p')

@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('action','user','record','timestamp')
