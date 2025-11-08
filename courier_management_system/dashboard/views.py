from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render
from django.db.models import Count
from couriers.models import Courier


@staff_member_required
def admin_dashboard(request):
    total = Courier.count() if hasattr(Courier, 'count') else Courier.objects.count()
    by_status = (
        Courier.objects.values('status').annotate(c=Count('id')).order_by()
    )
    delivered = next((x['c'] for x in by_status if x['status'] == Courier.STATUS_DELIVERED), 0)
    in_transit = next((x['c'] for x in by_status if x['status'] == Courier.STATUS_IN_TRANSIT), 0)
    pending = next((x['c'] for x in by_status if x['status'] == Courier.STATUS_PENDING), 0)
    cancelled = next((x['c'] for x in by_status if x['status'] == Courier.STATUS_CANCELLED), 0)

    chart_labels = [
        'Pending', 'In Transit', 'Delivered', 'Cancelled'
    ]
    chart_values = [pending, in_transit, delivered, cancelled]

    context = {
        'total': total,
        'delivered': delivered,
        'in_transit': in_transit,
        'pending': pending,
        'cancelled': cancelled,
        'chart_labels': chart_labels,
        'chart_values': chart_values,
        'latest': Courier.objects.order_by('-updated_at')[:10],
    }
    return render(request, 'dashboard/admin_dashboard.html', context)
