from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("conta_ec", "0005_datos_de_la_app_anterior")]

    operations = [
        migrations.AlterField(
            model_name="cuenta",
            name="codigo",
            field=models.CharField(
                help_text="Por niveles: 1, 1.1, 1.1.01, 1.1.01.01.",
                max_length=20,
                verbose_name="código",
            ),
        ),
        migrations.RemoveConstraint(
            model_name="periodocontable",
            name="conta_ec_periodo_unico",
        ),
        migrations.RemoveConstraint(
            model_name="empleado",
            name="conta_ec_empleado_unico",
        ),
    ]
