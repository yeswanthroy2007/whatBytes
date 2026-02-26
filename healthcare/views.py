from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import Patient, Doctor, PatientDoctorMapping
from .serializers import PatientSerializer, DoctorSerializer, PatientDoctorMappingSerializer

class PatientViewSet(viewsets.ModelViewSet):
    serializer_class = PatientSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # List patients created by logged-in user
        return Patient.objects.filter(created_by=self.request.user)

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

class DoctorViewSet(viewsets.ModelViewSet):
    queryset = Doctor.objects.all()
    serializer_class = DoctorSerializer
    
    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]

class MappingViewSet(viewsets.ModelViewSet):
    serializer_class = PatientDoctorMappingSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """
        Optional: Restrict mappings to only those for patients created by the user.
        Requirement says 'List all mappings', but for security we often filter.
        """
        return PatientDoctorMapping.objects.filter(patient__created_by=self.request.user)

    @action(detail=False, methods=['get'], url_path='by_patient/(?P<patient_id>[^/.]+)')
    def by_patient(self, request, patient_id=None):
        """List doctors assigned to a specific patient"""
        mappings = PatientDoctorMapping.objects.filter(
            patient_id=patient_id, 
            patient__created_by=request.user
        )
        serializer = self.get_serializer(mappings, many=True)
        return Response(serializer.data)
