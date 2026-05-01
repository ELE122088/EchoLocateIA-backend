from rest_framework import serializers
from django.contrib.auth.hashers import make_password
from .models import Usuario, Dispositivo, ConfiguracionIA, TareaPersonal


class UsuarioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Usuario
        fields = ['id', 'usuario', 'nombre', 'correo', 'clave']
        extra_kwargs = {
            'clave': {'write_only': True}  # la clave nunca se devuelve en respuestas
        }

    def create(self, validated_data):
        # Hashea la clave antes de guardar
        validated_data['clave'] = make_password(validated_data['clave'])
        return super().create(validated_data)

    def update(self, instance, validated_data):
        if 'clave' in validated_data:
            validated_data['clave'] = make_password(validated_data['clave'])
        return super().update(instance, validated_data)


class DispositivoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Dispositivo
        fields = ['id', 'id_usuario', 'modelo']


class ConfiguracionIASerializer(serializers.ModelSerializer):
    class Meta:
        model = ConfiguracionIA
        fields = ['id', 'id_dispositivo', 'frase_rescate', 'tono_persuasion']


class TareaPersonalSerializer(serializers.ModelSerializer):
    class Meta:
        model = TareaPersonal
        fields = ['id', 'id_usuario', 'descripcion', 'prioridad', 'fecha_limite', 'sincronizado']