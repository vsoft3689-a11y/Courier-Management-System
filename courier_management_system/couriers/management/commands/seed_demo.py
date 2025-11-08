from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from couriers.models import Courier, CourierStatusHistory


class Command(BaseCommand):
    help = 'Create sample users and courier records for demo/testing.'

    def handle(self, *args, **options):
        User = get_user_model()
        # Create staff admin user if not exists
        admin, _ = User.objects.get_or_create(
            username='admin',
            defaults={'email': 'admin@example.com', 'is_staff': True, 'is_superuser': True}
        )
        if not admin.password:
            admin.set_password('admin123')
            admin.save()

        # Create regular users
        u1, _ = User.objects.get_or_create(username='alice', defaults={'email': 'alice@example.com', 'phone_number': '9000000001'})
        if not u1.password:
            u1.set_password('alice123'); u1.save()
        u2, _ = User.objects.get_or_create(username='bob', defaults={'email': 'bob@example.com', 'phone_number': '9000000002'})
        if not u2.password:
            u2.set_password('bob123'); u2.save()

        # Create sample couriers
        def ensure_courier(**kwargs):
            c = Courier.objects.filter(product_name=kwargs['product_name'], receiver_email=kwargs['receiver_email']).first()
            if c:
                return c
            c = Courier.objects.create(**kwargs)
            CourierStatusHistory.objects.create(courier=c, status=c.status, timestamp=timezone.now(), remarks='Created')
            return c

        ensure_courier(
            product_name='Laptop', product_price=75000, product_weight=2.5,
            sender_name='Gadget Store', receiver_name='Alice', receiver_email='alice@example.com', receiver_phone='9000000001',
            origin='Delhi', destination='Bengaluru', status=Courier.STATUS_IN_TRANSIT,
            expected_delivery_date=timezone.now().date(), remarks='Handle with care'
        )
        ensure_courier(
            product_name='Books', product_price=1500, product_weight=1.2,
            sender_name='Book Shop', receiver_name='Bob', receiver_email='bob@example.com', receiver_phone='9000000002',
            origin='Pune', destination='Mumbai', status=Courier.STATUS_PENDING,
            expected_delivery_date=timezone.now().date(), remarks='Urgent'
        )

        self.stdout.write(self.style.SUCCESS('Seed data created.'))
