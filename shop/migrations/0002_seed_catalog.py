from django.db import migrations


def seed_catalog(apps, schema_editor):
    Category = apps.get_model("shop", "Category")
    Brand = apps.get_model("shop", "Brand")
    Product = apps.get_model("shop", "Product")

    gloves_cat, _ = Category.objects.get_or_create(
        name="Перчатки",
        defaults={"description": "Боксёрские и тренировочные перчатки"},
    )
    protection_cat, _ = Category.objects.get_or_create(
        name="Защита",
        defaults={"description": "Защитная экипировка и аксессуары"},
    )
    inventory_cat, _ = Category.objects.get_or_create(
        name="Инвентарь",
        defaults={"description": "Груши, лапы и прочий инвентарь"},
    )

    brand, _ = Brand.objects.get_or_create(
        name="Boxing 777",
        defaults={"country": "Россия"},
    )

    Product.objects.get_or_create(
        name="Боксёрские перчатки",
        defaults={
            "category": gloves_cat,
            "brand": brand,
            "price": "4990.00",
            "stock": 20,
            "description": "Кожа, 12 унций, для спарринга.",
        },
    )
    Product.objects.get_or_create(
        name="Бинты 4,5 м",
        defaults={
            "category": protection_cat,
            "brand": brand,
            "price": "590.00",
            "stock": 100,
            "description": "Хлопок, фиксация кисти.",
        },
    )
    Product.objects.get_or_create(
        name="Боксёрская груша",
        defaults={
            "category": inventory_cat,
            "brand": brand,
            "price": "8500.00",
            "stock": 10,
            "description": "Наполнитель, крепление в комплекте.",
        },
    )
    Product.objects.get_or_create(
        name="Защита челюсти",
        defaults={
            "category": protection_cat,
            "brand": brand,
            "price": "1290.00",
            "stock": 60,
            "description": "Двухслойная, регулируемая.",
        },
    )


def unseed_catalog(apps, schema_editor):
    Product = apps.get_model("shop", "Product")
    Brand = apps.get_model("shop", "Brand")
    Category = apps.get_model("shop", "Category")

    Product.objects.filter(
        name__in=[
            "Боксёрские перчатки",
            "Бинты 4,5 м",
            "Боксёрская груша",
            "Защита челюсти",
        ]
    ).delete()
    Brand.objects.filter(name="Boxing 777").delete()
    Category.objects.filter(name__in=["Перчатки", "Защита", "Инвентарь"]).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("shop", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_catalog, reverse_code=unseed_catalog),
    ]

