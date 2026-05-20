from django.urls import path
from . import views

urlpatterns = [
    path('', views.ReservaListView.as_view(), name='reserva_lista'),
    path('nueva/', views.ReservaCreateView.as_view(), name='reserva_crear'),
    path('<int:pk>/editar/', views.ReservaUpdateView.as_view(), name='reserva_editar'),
    path('<int:pk>/eliminar/', views.ReservaDeleteView.as_view(), name='reserva_eliminar'),
    path('<int:pk>/aprobar/', views.ReservaAprobacionView.as_view(), name='reserva_aprobar'),
    path('exportar/', views.ExportarCSVView.as_view(), name='exportar_csv'),
]