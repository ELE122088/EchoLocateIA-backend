from django.db import models


class Usuario(models.Model):
    usuario = models.CharField(max_length=20, unique=True)
    nombre = models.CharField(max_length=100)
    correo = models.CharField(max_length=50, unique=True)
    clave = models.CharField(max_length=100)

    class Meta:
        db_table = 'usuarios'

    def __str__(self):
        return self.usuario


class Dispositivo(models.Model):
    id_usuario = models.ForeignKey(
        Usuario,
        on_delete=models.CASCADE,
        db_column='id_usuario'
    )
    modelo = models.CharField(max_length=200)

    class Meta:
        db_table = 'dispositivos'

    def __str__(self):
        return self.modelo


class ConfiguracionIA(models.Model):
    TONO_CHOICES = [
        ('motivador', 'Motivador'),
        ('logico', 'Lógico'),
        ('directo', 'Directo'),
    ]

    id_dispositivo = models.OneToOneField(
        Dispositivo,
        on_delete=models.CASCADE,
        db_column='id_dispositivo'
    )
    frase_rescate = models.CharField(max_length=200)
    tono_persuasion = models.CharField(
        max_length=50,
        choices=TONO_CHOICES,
        default='logico'
    )

    class Meta:
        db_table = 'configuracion_ia'

    def __str__(self):
        return f"Config de {self.id_dispositivo}"


class TareaPersonal(models.Model):
    PRIORIDAD_CHOICES = [
        ('Alta', 'Alta'),
        ('Media', 'Media'),
        ('Baja', 'Baja'),
    ]

    id_usuario = models.ForeignKey(
        Usuario,
        on_delete=models.CASCADE,
        db_column='id_usuario'
    )
    descripcion = models.TextField()
    prioridad = models.CharField(
        max_length=20,
        choices=PRIORIDAD_CHOICES,
        default='Media'
    )
    fecha_limite = models.DateTimeField(null=True, blank=True)
    sincronizado = models.BooleanField(default=False)

    class Meta:
        db_table = 'tareas_personales'

    def __str__(self):
        return self.descripcion[:50]

# Create your models here.
