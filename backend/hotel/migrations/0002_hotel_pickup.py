from django.db import migrations


def set_pickup_price(apps, schema_editor):
    service = apps.get_model("hotel", "ExtraService")
    service.objects.using(schema_editor.connection.alias).filter(
        slug="pet-taxi", name="Pet taxi", price_amd=8000
    ).update(name="Hotel pickup", price_amd=1000)


def restore_taxi_price(apps, schema_editor):
    service = apps.get_model("hotel", "ExtraService")
    service.objects.using(schema_editor.connection.alias).filter(
        slug="pet-taxi", name="Hotel pickup", price_amd=1000
    ).update(name="Pet taxi", price_amd=8000)


class Migration(migrations.Migration):
    dependencies = [("hotel", "0001_initial")]
    operations = [migrations.RunPython(set_pickup_price, restore_taxi_price)]
