from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import BasePermission, IsAdminUser, IsAuthenticated
from .models import StudentRecord
from .serializers import StudentRecordSerializer

class IsAdminOrFaculty(BasePermission):
    def has_permission(self, request, view):
        return request.user.groups.filter(name__in=['Admin', 'Faculty']).exists()

# ViewSet
class StudentRecordViewSet(ModelViewSet):
    serializer_class = StudentRecordSerializer

    def get_queryset(self):
        """
        Admins and Faculty see all records.
        Students see ONLY their own records.
        """
        user = self.request.user
        if user.groups.filter(name__in=['Admin', 'Faculty']).exists() or user.is_superuser:
            return StudentRecord.objects.all()
        return StudentRecord.objects.filter(owner=user)

    def get_permissions(self):
        """
        Assign permissions based on the action.
        """
        if self.action in ['create', 'destroy']:
            permission_classes = [IsAdminUser] # Django's built-in Admin check
        elif self.action in ['update', 'partial_update']:
            permission_classes = [IsAdminOrFaculty]
        else: # 'list' and 'retrieve'
            permission_classes = [IsAuthenticated]
            
        return [permission() for permission in permission_classes]