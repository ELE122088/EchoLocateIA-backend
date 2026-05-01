from rest_framework import viewsets, status
from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth.hashers import check_password
from .models import Usuario, Dispositivo, ConfiguracionIA, TareaPersonal
from .serializers import (
    UsuarioSerializer, DispositivoSerializer,
    ConfiguracionIASerializer, TareaPersonalSerializer
)
import os
import uuid
from django.conf import settings

try:
    import speech_recognition as sr
    from pydub import AudioSegment
    SPEECH_AVAILABLE = True
except ImportError:
    SPEECH_AVAILABLE = False

# ── TRANSCRIPCIÓN DE AUDIO ──────────────────────────────────
@api_view(['POST'])
@permission_classes([AllowAny])
@authentication_classes([])
def transcribir_audio(request):
    if not SPEECH_AVAILABLE:
        return Response({
            'error': 'Librerías de voz no instaladas en el servidor.',
            'debug': 'Ejecuta: docker exec -it echolocate_django pip install SpeechRecognition pydub'
        }, status=503)

    if 'audio' not in request.FILES:
        return Response({'error': 'No se recibió ningún archivo de audio'}, status=400)
    
    audio_file = request.FILES['audio']
    # Generar nombres únicos para evitar choques en modo monitor
    unique_id = str(uuid.uuid4())
    temp_orig = os.path.join(settings.BASE_DIR, f'temp_{unique_id}_orig')
    temp_wav = os.path.join(settings.BASE_DIR, f'temp_{unique_id}.wav')
    
    try:
        with open(temp_orig, 'wb+') as destination:
            for chunk in audio_file.chunks():
                destination.write(chunk)
        
        # Verificar que el archivo tenga contenido
        if os.path.getsize(temp_orig) < 100:
             return Response({'error': 'Archivo de audio demasiado pequeño'}, status=400)

        # Convertir a WAV usando pydub con manejo de errores
        try:
            audio = AudioSegment.from_file(temp_orig)
            audio.export(temp_wav, format="wav")
        except Exception as e:
            return Response({'error': f'No se pudo procesar el formato de audio: {e}'}, status=400)

        recognizer = sr.Recognizer()
        recognizer.energy_threshold = 300 # Más sensible a voces bajas
        recognizer.dynamic_energy_threshold = True
        
        with sr.AudioFile(temp_wav) as source:
            # Ajustar para ruido ambiental (más tiempo para mayor precisión)
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio_data = recognizer.record(source)
            try:
                text = recognizer.recognize_google(audio_data, language='es-ES')
                return Response({'text': text})
            except sr.UnknownValueError:
                # Si no entiende nada, devolvemos texto vacío en lugar de error 500
                return Response({'text': ''}, status=200)
            
    except Exception as e:
        import traceback
        traceback.print_exc()
        return Response({'error': str(e)}, status=500)
    finally:
        # Limpiar archivos temporales
        for p in [temp_orig, temp_wav]:
            if os.path.exists(p):
                try: os.remove(p)
                except: pass


# ── LOGIN personalizado con JWT ──────────────────────────────
@api_view(['POST'])
def login(request):
    usuario = request.data.get('usuario')
    clave = request.data.get('clave')

    try:
        user = Usuario.objects.get(usuario=usuario)
    except Usuario.DoesNotExist:
        return Response({'error': 'Usuario no encontrado'}, status=404)

    if not check_password(clave, user.clave):
        return Response({'error': 'Contraseña incorrecta'}, status=401)

    # Genera tokens JWT manualmente
    refresh = RefreshToken()
    refresh['user_id'] = user.id
    refresh['usuario'] = user.usuario

    return Response({
        'access': str(refresh.access_token),
        'refresh': str(refresh),
        'user_id': user.id,
        'usuario': user.usuario,
        'nombre': user.nombre,
    })


# ── CRUD Usuarios ────────────────────────────────────────────
class UsuarioViewSet(viewsets.ModelViewSet):
    queryset = Usuario.objects.all()
    serializer_class = UsuarioSerializer
    authentication_classes = [] # Evita que JWT intente buscar en auth_user


# ── CRUD Dispositivos ────────────────────────────────────────
class DispositivoViewSet(viewsets.ModelViewSet):
    queryset = Dispositivo.objects.all()
    serializer_class = DispositivoSerializer


# ── CRUD Configuración IA ────────────────────────────────────
class ConfiguracionIAViewSet(viewsets.ModelViewSet):
    queryset = ConfiguracionIA.objects.all()
    serializer_class = ConfiguracionIASerializer


# ── CRUD Tareas Personales ───────────────────────────────────
class TareaPersonalViewSet(viewsets.ModelViewSet):
    queryset = TareaPersonal.objects.all()
    serializer_class = TareaPersonalSerializer
    permission_classes = [AllowAny]
    authentication_classes = []  # No usar JWT (usa modelo custom, no auth.User)

    # Filtra tareas por usuario si se pasa ?id_usuario=X
    def get_queryset(self):
        qs = super().get_queryset()
        id_usuario = self.request.query_params.get('id_usuario')
        if id_usuario:
            qs = qs.filter(id_usuario=id_usuario)
        return qs