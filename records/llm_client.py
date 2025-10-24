import requests
from django.conf import settings

def call_ollama(model_name: str, prompt: str, timeout: int = 120):
    host = settings.OLLAMA_HOSTS.get(model_name) or settings.DEFAULT_OLLAMA_HOST
    url = f"{host}/api/generate"
    payload = {"model": model_name, "prompt": prompt}
    resp = requests.post(url, json=payload, timeout=timeout)
    resp.raise_for_status()
    return resp.json()
