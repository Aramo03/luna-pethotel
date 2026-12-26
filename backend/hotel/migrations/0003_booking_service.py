from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [("hotel", "0002_hotel_pickup")]
    operations = [
        migrations.AddField(
            model_name="booking",
            name="service",
            field=models.CharField(blank=True, max_length=80),
        ),
        migrations.AlterField(
            model_name="booking",
            name="room",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                to="hotel.room",
            ),
        ),
    ]
