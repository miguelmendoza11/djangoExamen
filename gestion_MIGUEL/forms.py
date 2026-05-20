from django import forms
from .models import Reserva

class ReservaForm(forms.ModelForm):
    class Meta:
        model = Reserva
        fields = ['laboratorio', 'fecha', 'hora_inicio', 'hora_fin', 'motivo']
        widgets = {
            'fecha': forms.DateInput(attrs={'type': 'date'}),
            'hora_inicio': forms.TimeInput(attrs={'type': 'time'}),
            'hora_fin': forms.TimeInput(attrs={'type': 'time'}),
            'motivo': forms.Textarea(attrs={'rows': 3}),
        }

    def clean(self):
        cleaned_data = super().clean()
        laboratorio = cleaned_data.get('laboratorio')
        fecha = cleaned_data.get('fecha')
        hora_inicio = cleaned_data.get('hora_inicio')
        hora_fin = cleaned_data.get('hora_fin')

        # Validar que hora_fin sea mayor que hora_inicio
        if hora_inicio and hora_fin:
            if hora_fin <= hora_inicio:
                raise forms.ValidationError('La hora de fin debe ser mayor a la hora de inicio.')

        # Validar conflictos de horario
        if laboratorio and fecha and hora_inicio and hora_fin:
            reservas = Reserva.objects.filter(
                laboratorio=laboratorio,
                fecha=fecha,
                estado__in=['pendiente', 'aprobada']
            )
            # Excluir la reserva actual si es edición
            if self.instance.pk:
                reservas = reservas.exclude(pk=self.instance.pk)

            for r in reservas:
                if not (hora_fin <= r.hora_inicio or hora_inicio >= r.hora_fin):
                    raise forms.ValidationError(
                        f'Conflicto de horario con una reserva existente de {r.hora_inicio} a {r.hora_fin}.'
                    )

        return cleaned_data