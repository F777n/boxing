from django.db import migrations


def create_demo_customer(apps, schema_editor):
    Customer = apps.get_model("shop", "Customer")
    Customer.objects.get_or_create(
        full_name="Гость магазина",
        defaults={
            "phone": "+79000000000",
            "email": "guest@boxing.local",
            "city": "Москва",
        },
    )


class Migration(migrations.Migration):
    dependencies = [
        ("shop", "0003_cart_cartitem"),
    ]

    operations = [
        migrations.RunPython(create_demo_customer, migrations.RunPython.noop),
    ]
