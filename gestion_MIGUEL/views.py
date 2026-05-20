import csv
from django.http import HttpResponse
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, View
from django.shortcuts import get_object_or_404, redirect
from .models import Reserva
from .forms import ReservaForm


def es_admin(user):
    return user.groups.filter(name='Administrador').exists() or user.is_superuser


def es_docente(user):
    return user.groups.filter(name='Docente').exists()


class ReservaListView(LoginRequiredMixin, ListView):
    model = Reserva
    template_name = 'reservas/lista.html'
    context_object_name = 'reservas'

    def get_queryset(self):
        qs = Reserva.objects.all() if es_admin(self.request.user) else Reserva.objects.filter(usuario=self.request.user)
        fecha = self.request.GET.get('fecha')
        laboratorio = self.request.GET.get('laboratorio')
        if fecha:
            qs = qs.filter(fecha=fecha)
        if laboratorio:
            qs = qs.filter(laboratorio__icontains=laboratorio)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['es_admin'] = es_admin(self.request.user)
        context['total'] = self.get_queryset().count()
        context['aprobadas'] = self.get_queryset().filter(estado='aprobada').count()
        context['pendientes'] = self.get_queryset().filter(estado='pendiente').count()
        context['rechazadas'] = self.get_queryset().filter(estado='rechazada').count()
        return context


class ReservaCreateView(LoginRequiredMixin, CreateView):
    model = Reserva
    form_class = ReservaForm
    template_name = 'reservas/form.html'
    success_url = reverse_lazy('reserva_lista')

    def form_valid(self, form):
        form.instance.usuario = self.request.user
        return super().form_valid(form)


class ReservaUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Reserva
    form_class = ReservaForm
    template_name = 'reservas/form.html'
    success_url = reverse_lazy('reserva_lista')

    def test_func(self):
        reserva = self.get_object()
        return reserva.estado == 'pendiente' and (reserva.usuario == self.request.user or es_admin(self.request.user))


class ReservaDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Reserva
    template_name = 'reservas/confirmar_eliminar.html'
    success_url = reverse_lazy('reserva_lista')

    def test_func(self):
        reserva = self.get_object()
        return reserva.estado == 'pendiente' and (reserva.usuario == self.request.user or es_admin(self.request.user))


class ReservaAprobacionView(LoginRequiredMixin, UserPassesTestMixin, View):
    def test_func(self):
        return es_admin(self.request.user)

    def post(self, request, pk):
        reserva = get_object_or_404(Reserva, pk=pk)
        accion = request.POST.get('accion')
        if accion == 'aprobar':
            reserva.estado = 'aprobada'
        elif accion == 'rechazar':
            reserva.estado = 'rechazada'
        reserva.save()
        return redirect('reserva_lista')


class ExportarCSVView(LoginRequiredMixin, View):
    def get(self, request):
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="reservas.csv"'
        writer = csv.writer(response)
        writer.writerow(['Usuario', 'Laboratorio', 'Fecha', 'Hora Inicio', 'Hora Fin', 'Estado', 'Motivo'])
        reservas = Reserva.objects.all() if es_admin(request.user) else Reserva.objects.filter(usuario=request.user)
        for r in reservas:
            writer.writerow([r.usuario.username, r.laboratorio, r.fecha, r.hora_inicio, r.hora_fin, r.estado, r.motivo])
        return response