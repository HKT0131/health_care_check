import uuid
from django.db import models
from django.conf import settings

class Record(models.Model):
    STATUS_CHOICES = [
        ('pending','pending'),('processing','processing'),('done','done'),('failed','failed')
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255, blank=True, null=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    audio_file = models.FileField(upload_to='audio/')
    audio_format = models.CharField(max_length=20, blank=True, null=True)
    audio_duration_sec = models.FloatField(blank=True, null=True)
    sample_rate = models.IntegerField(blank=True, null=True)
    channels = models.IntegerField(blank=True, null=True)
    language = models.CharField(max_length=10, default='ja')
    transcription_text = models.TextField(blank=True, null=True)
    stt_engine = models.CharField(max_length=100, blank=True, null=True)
    stt_model_version = models.CharField(max_length=100, blank=True, null=True)
    stt_time_sec = models.FloatField(blank=True, null=True)
    llm_engine = models.CharField(max_length=100, blank=True, null=True)
    llm_model_version = models.CharField(max_length=100, blank=True, null=True)
    llm_time_sec = models.FloatField(blank=True, null=True)
    soap_s = models.TextField(blank=True, null=True)
    soap_o = models.TextField(blank=True, null=True)
    soap_a = models.TextField(blank=True, null=True)
    soap_p = models.TextField(blank=True, null=True)
    tags = models.JSONField(blank=True, null=True)
    patient_identifier = models.CharField(max_length=255, blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    deleted = models.BooleanField(default=False)

    def __str__(self):
        return f"Record {self.id} - {self.title or 'untitled'}"

class AuditLog(models.Model):
    record = models.ForeignKey(Record, on_delete=models.SET_NULL, null=True, blank=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=50)
    timestamp = models.DateTimeField(auto_now_add=True)
    details = models.JSONField(blank=True, null=True)

    def __str__(self):
        return f"Audit {self.action} @ {self.timestamp}"
