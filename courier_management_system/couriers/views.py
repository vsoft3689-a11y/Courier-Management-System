from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.http import JsonResponse

from .models import Courier, CourierStatusHistory
from .forms import CourierCreateForm, StatusUpdateForm


def is_staff(user):
    return user.is_authenticated and user.is_staff


@login_required
def user_dashboard(request):
    # Show couriers linked to user's email or phone
    email = request.user.email
    phone = getattr(request.user, 'phone_number', None)
    qs = Courier.objects.all()
    if email:
        qs = qs.filter(receiver_email__iexact=email) | qs.filter(receiver_phone=phone)
    elif phone:
        qs = qs.filter(receiver_phone=phone)
    else:
        qs = Courier.objects.none()
    qs = qs.order_by('-updated_at')
    return render(request, 'couriers/user_dashboard.html', {'couriers': qs})


@user_passes_test(is_staff)
def create_courier(request):
    if request.method == 'POST':
        form = CourierCreateForm(request.POST)
        if form.is_valid():
            courier = form.save(commit=False)
            courier.created_by = request.user
            courier.save()
            # Initial history at creation time
            CourierStatusHistory.objects.create(
                courier=courier,
                status=courier.status,
                timestamp=timezone.now(),
                remarks=courier.remarks,
                created_by=request.user,
            )
            messages.success(request, f'Courier created with Tracking ID {courier.tracking_id}')
            return redirect('couriers:courier_detail', tracking_id=courier.tracking_id)
    else:
        form = CourierCreateForm()
    return render(request, 'couriers/courier_create.html', {'form': form})


@user_passes_test(is_staff)
def update_status(request, tracking_id):
    courier = get_object_or_404(Courier, tracking_id=tracking_id)
    if request.method == 'POST':
        form = StatusUpdateForm(request.POST)
        if form.is_valid():
            hist = form.save(commit=False)
            hist.courier = courier
            hist.created_by = request.user
            hist.save()
            # Update courier current status and updated_at
            courier.status = hist.status
            courier.updated_at = timezone.now()
            courier.save(update_fields=['status', 'updated_at'])
            messages.success(request, 'Status updated.')
            return redirect('couriers:courier_detail', tracking_id=courier.tracking_id)
    else:
        form = StatusUpdateForm(initial={'timestamp': timezone.now()})
    return render(request, 'couriers/status_update.html', {'form': form, 'courier': courier})


def courier_detail(request, tracking_id):
    courier = get_object_or_404(Courier, tracking_id=tracking_id)
    history = courier.history.all()
    return render(request, 'couriers/courier_detail.html', {'courier': courier, 'history': history})


# Public tracking by tracking ID

def track(request):
    tracking_id = request.GET.get('tracking_id')
    result = None
    if tracking_id:
        try:
            c = Courier.objects.get(tracking_id=tracking_id)
            result = {
                'tracking_id': c.tracking_id,
                'status': c.status,
                'origin': c.origin,
                'destination': c.destination,
                'current_location': c.destination if c.status == Courier.STATUS_DELIVERED else c.origin,
                'updated_at': c.updated_at,
            }
        except Courier.DoesNotExist:
            result = None
    return render(request, 'couriers/track_public.html', {'result': result})


def api_track(request, tracking_id):
    try:
        c = Courier.objects.get(tracking_id=tracking_id)
        events = list(c.history.values('status', 'timestamp', 'remarks'))
        data = {
            'tracking_id': c.tracking_id,
            'status': c.status,
            'origin': c.origin,
            'destination': c.destination,
            'updated_at': c.updated_at.isoformat() if c.updated_at else None,
            'events': events,
        }
        return JsonResponse({'ok': True, 'data': data})
    except Courier.DoesNotExist:
        return JsonResponse({'ok': False, 'error': 'not found'}, status=404)
