from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('catalogo', '0009_orientacao_alter_aprendiz_options_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='aprendiz',
            name='codigo_cadastro',
            field=models.CharField(
                blank=True,
                max_length=32,
                null=True,
                unique=True
            ),
        ),
    ]
