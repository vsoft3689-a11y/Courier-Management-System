from django.shortcuts import render
from django.contrib import messages
from django.http import JsonResponse
from .forms import TrackingForm
from .utils import get_tracking_record, status_presentation, build_flow_steps
from .models import Tracking


def home(request):
    context = {}
    if request.method == 'POST':
        form = TrackingForm(request.POST)
        if form.is_valid():
            tracking_id = form.cleaned_data['tracking_id']
            # DB-first lookup
            try:
                t = Tracking.objects.get(tracking_id=tracking_id)
                record = {
                    'status': t.status,
                    'location': t.current_location,
                    'updated_at': t.updated_at,
                }
            except Tracking.DoesNotExist:
                record = get_tracking_record(tracking_id)
            if record:
                pres = status_presentation(record.get('status'))
                context.update({
                    'found': True,
                    'tracking_id': tracking_id,
                    'status': pres,
                    'record': record,
                })
            else:
                messages.error(request, 'Tracking ID not found. Please check and try again.')
                context['found'] = False
        else:
            messages.error(request, 'Please enter a valid Tracking ID.')
        context['form'] = form
    else:
        context['form'] = TrackingForm()
    return render(request, 'tracking/home.html', context)


def detail(request, tracking_id: str):
    # DB-first lookup, fallback to JSON data
    try:
        t = Tracking.objects.get(tracking_id=tracking_id)
        record = {
            'status': t.status,
            'location': t.current_location,
            'updated_at': t.updated_at,
            # events omitted; build_flow_steps will derive
        }
    except Tracking.DoesNotExist:
        record = get_tracking_record(tracking_id)
        if not record:
            messages.error(request, 'Tracking ID not found. Please check and try again.')
            return render(request, 'tracking/home.html', {'form': TrackingForm(), 'found': False})

    status_info = status_presentation(record.get('status'))
    return render(request, 'tracking/detail.html', {
        'tracking_id': tracking_id,
        'record': record,
        'status': status_info,
        'steps': build_flow_steps(record),
    })


def api_track(request, tracking_id: str):
    """Return JSON status and basic details for a tracking ID.
    DB-first; falls back to JSON sample data if not found.
    """
    try:
        t = Tracking.objects.get(tracking_id=tracking_id)
        data = {
            'tracking_id': tracking_id,
            'status': t.status,
            'location': t.current_location,
            'updated_at': t.updated_at.isoformat() if t.updated_at else None,
        }
        return JsonResponse({'ok': True, 'data': data})
    except Tracking.DoesNotExist:
        record = get_tracking_record(tracking_id)
        if not record:
            return JsonResponse({'ok': False, 'error': 'not found'}, status=404)
        return JsonResponse({'ok': True, 'data': {'tracking_id': tracking_id, **record}})
