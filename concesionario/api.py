from rest_framework import generics, serializers
from rest_framework.permissions import IsAuthenticated

from .models import Historial, Vehiculo


class VehiculoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vehiculo
        fields = ["id", "marca", "modelo", "anio", "color", "kilometraje", "precio", "imagen_url", "estado"]
        read_only_fields = ["estado"]


class VehiculoApi(generics.ListCreateAPIView):
    queryset = Vehiculo.objects.all()
    serializer_class = VehiculoSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        vehiculo = serializer.save()
        Historial.objects.create(
            usuario=self.request.user, accion="API", descripcion=f"Registró por API el vehículo {vehiculo}"
        )
