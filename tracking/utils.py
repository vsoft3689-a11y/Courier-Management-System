import json
import os
from functools import lru_cache
from typing import Optional, Dict


DATA_FILE = os.path.join(os.path.dirname(__file__), 'data', 'tracking_data.json')


@lru_cache(maxsize=1)
def _load_data_cached() -> Dict[str, dict]:
    if not os.path.exists(DATA_FILE):
        return {}
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
        # Normalize keys to string
        return {str(k).strip(): v for k, v in data.items()}
    except Exception:
        return {}


def get_tracking_record(tracking_id: str) -> Optional[dict]:
    tracking_id = (tracking_id or '').strip()
    if not tracking_id:
        return None
    data = _load_data_cached()
    return data.get(tracking_id)


def status_presentation(status: str) -> dict:
    s = (status or '').strip().lower().replace('_', ' ')
    mapping = {
        'delivered': {
            'color': 'success',
            'icon': 'bi-check-circle-fill',
            'label': 'Delivered',
        },
        'in transit': {
            'color': 'primary',
            'icon': 'bi-truck',
            'label': 'In Transit',
        },
        'out for delivery': {
            'color': 'warning',
            'icon': 'bi-box-seam',
            'label': 'Out for Delivery',
        },
        'pending': {
            'color': 'secondary',
            'icon': 'bi-hourglass-split',
            'label': 'Pending',
        },
        'exception': {
            'color': 'danger',
            'icon': 'bi-exclamation-octagon-fill',
            'label': 'Exception',
        },
    }
    return mapping.get(s, {
        'color': 'info',
        'icon': 'bi-info-circle-fill',
        'label': status or 'Unknown',
    })


def build_flow_steps(record: dict) -> list:
    """Return a list of steps for a flowchart-style tracker.
    Each step: {title, timestamp, state: done|current|todo, icon, color}
    Prefers explicit events in record['events'], otherwise derives from status.
    """
    events = record.get('events') or []
    if events:
        # Normalize provided events
        steps = []
        last_index = len(events) - 1
        for i, ev in enumerate(events):
            status_info = status_presentation(ev.get('status'))
            state = 'todo'
            if i < last_index:
                state = 'done'
            elif i == last_index:
                state = 'current'
            steps.append({
                'title': ev.get('status', 'Update'),
                'timestamp': ev.get('time'),
                'location': ev.get('location'),
                'state': state,
                'icon': status_info['icon'],
                'color': status_info['color'],
            })
        return steps

    # Derive simple default flow from status
    status = (record.get('status') or '').strip().lower()
    base_flow = [
        ('Order Placed', 'secondary', 'bi-clipboard-check'),
        ('Picked Up', 'secondary', 'bi-bag-check'),
        ('In Transit', 'primary', 'bi-truck'),
        ('Out for Delivery', 'warning', 'bi-box-seam'),
        ('Delivered', 'success', 'bi-check-circle-fill'),
    ]
    # If exception, end with exception step instead of delivered
    if status == 'exception':
        base_flow[-1] = ('Exception', 'danger', 'bi-exclamation-octagon-fill')

    # Determine current index based on status
    order = {
        'order placed': 0,
        'picked up': 1,
        'in transit': 2,
        'out for delivery': 3,
        'delivered': 4,
        'exception': 4,
        'pending': 0,
    }
    cur = order.get(status, 1)
    steps = []
    for i, (title, color, icon) in enumerate(base_flow):
        if i < cur:
            state = 'done'
        elif i == cur:
            state = 'current'
        else:
            state = 'todo'
        steps.append({
            'title': title,
            'timestamp': None,
            'location': record.get('location'),
            'state': state,
            'icon': icon,
            'color': color,
        })
    return steps


# ----- New helper for importing JSON data into the database -----
def import_json_to_db(json_path: Optional[str] = None) -> dict:
    """Read tracking/data/tracking_data.json and upsert DB rows.
    This function is safe to call multiple times; it will update Tracking rows
    and create TrackingEvent rows if they don't already exist for the same
    timestamp+location+status combination.
    """
    try:
        from django.conf import settings
        from django.utils.dateparse import parse_datetime
        from django.utils import timezone
        from .models import Tracking, TrackingEvent
    except Exception:
        # If models are not ready (e.g., during early import), do nothing.
        return {'created': 0, 'updated': 0}

    import json as _json

    if json_path is None:
        json_path = os.path.join(os.path.dirname(__file__), 'data', 'tracking_data.json')

    if not os.path.exists(json_path):
        return {'created': 0, 'updated': 0}

    with open(json_path, 'r', encoding='utf-8') as f:
        data = _json.load(f)

    created = 0
    updated = 0
    for tid, rec in data.items():
        status = rec.get('status') or 'PENDING'
        # Normalize status like "In Transit" -> "IN_TRANSIT"
        status_code = str(status).strip().upper().replace(' ', '_')
        tracking_obj, is_created = Tracking.objects.update_or_create(
            tracking_id=str(tid).strip(),
            defaults={
                'status': status_code,
                'current_location': rec.get('location', '') or '',
                'origin': rec.get('origin', '') or '',
                'destination': rec.get('destination', '') or '',
            }
        )
        if is_created:
            created += 1
        else:
            updated += 1

        events = rec.get('events') or []
        for ev in events:
            raw_time = ev.get('time') or ev.get('timestamp')
            dt = parse_datetime(raw_time) if raw_time else None
            if dt is None:
                dt = timezone.now()
            ev_status = (ev.get('status') or status_code)
            ev_status = str(ev_status).strip().upper().replace(' ', '_')
            exists = TrackingEvent.objects.filter(
                tracking=tracking_obj,
                timestamp=dt,
                status=ev_status,
                location=ev.get('location', '') or '',
            ).exists()
            if not exists:
                TrackingEvent.objects.create(
                    tracking=tracking_obj,
                    status=ev_status,
                    description=ev.get('description', '') or '',
                    location=ev.get('location', '') or '',
                    timestamp=dt,
                )

    return {'created': created, 'updated': updated}
