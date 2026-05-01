from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'usuarios', views.UsuarioViewSet)
router.register(r'dispositivos', views.DispositivoViewSet)
router.register(r'configuracion', views.ConfiguracionIAViewSet)
router.register(r'tareas', views.TareaPersonalViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('login/', views.login, name='login'),
    path('transcribir/', views.transcribir_audio, name='transcribir'),
]