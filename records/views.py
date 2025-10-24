from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from .models import Record
from .forms import UploadForm
from django.conf import settings
from .llm_client import call_ollama

def index(request):
    qs = Record.objects.filter(deleted=False).order_by('-created_at')
    return render(request, 'records/index.html', {'records': qs})


@login_required
def upload(request):
    if request.method == 'POST':
        form = UploadForm(request.POST, request.FILES)
        if form.is_valid():
            rec = form.save(commit=False)
            rec.created_by = request.user
            rec.status = 'pending'
            rec.save()
            # TODO: enqueue STT+LLM job
            return redirect('records:detail', pk=rec.pk)
    else:
        form = UploadForm()
    return render(request, 'records/upload.html', {'form': form})


@login_required
def detail(request, pk):
    rec = get_object_or_404(Record, pk=pk)
    return render(request, 'records/detail.html', {'rec': rec})


def api_record(request, pk):
    """Return JSON summary for a record to be loaded into the center pane via AJAX."""
    rec = get_object_or_404(Record, pk=pk)
    data = {
        'id': str(rec.id),
        'title': rec.title,
        'created_at': rec.created_at.isoformat(),
        'status': rec.status,
        'transcription_text': rec.transcription_text or '',
        'soap_s': rec.soap_s or '',
        'soap_o': rec.soap_o or '',
        'soap_a': rec.soap_a or '',
        'soap_p': rec.soap_p or '',
        'patient_identifier': rec.patient_identifier or '',
        'tags': rec.tags or {},
        'audio_url': rec.audio_file.url if rec.audio_file else None,
    }
    return JsonResponse(data)


@login_required
def edit(request, pk):
    rec = get_object_or_404(Record, pk=pk)
    if request.method == 'POST':
        form = UploadForm(request.POST, request.FILES, instance=rec)
        if form.is_valid():
            form.save()
            return redirect('records:detail', pk=rec.pk)
    else:
        form = UploadForm(instance=rec)
    return render(request, 'records/edit.html', {'form': form, 'rec': rec})
