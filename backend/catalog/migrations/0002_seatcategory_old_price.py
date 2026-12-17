from decimal import Decimal
from django.core.validators import MinValueValidator
from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [("catalog", "0001_initial")]
    operations = [
        migrations.AddField(
            model_name="seatcategory", name="old_price",
            field=models.DecimalField("Старая цена, ₽", max_digits=10, decimal_places=2,
                                      null=True, blank=True,
                                      validators=[MinValueValidator(Decimal("0.01"))]),
        ),
    ]
