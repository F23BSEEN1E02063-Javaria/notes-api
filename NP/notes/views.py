from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated
from .models import Note
from .serializers import NoteSerializer
from django.db.models import Q
from rest_framework.exceptions import PermissionDenied
from rest_framework.decorators import action
from rest_framework.response import Response

class NoteViewSet(ModelViewSet):
    serializer_class = NoteSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        queryset = Note.objects.filter(owner=user, is_deleted=False)

        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(Q(title__icontains=search) | Q(content__icontains=search))

        pinned = self.request.query_params.get('pinned')
        if pinned is not None:
            queryset = queryset.filter(is_pinned=pinned.lower() == 'true')

        archived = self.request.query_params.get('archived')
        if archived is not None:
            queryset = queryset.filter(is_archived=archived.lower() == 'true')

        tags = self.request.query_params.get('tags')
        if tags:
            queryset = queryset.filter(tags__icontains=tags)

        return queryset

    def perform_create(self, serializer):
        if self.request.user.is_authenticated:
            serializer.save(owner=self.request.user)
        else:
            raise PermissionDenied("Login required")

    def perform_destroy(self, instance):
        # Soft delete
        instance.is_deleted = True
        instance.save()

    @action(detail=False, methods=['get'])
    def trash(self, request):
        queryset = Note.objects.filter(owner=request.user, is_deleted=True)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)