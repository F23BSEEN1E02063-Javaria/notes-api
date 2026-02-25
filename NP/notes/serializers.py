from rest_framework import serializers
from .models import Note

class NoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Note
        fields = ['id', 'title', 'content', 'is_deleted', 'reminder', 'tags',
                  'is_pinned', 'is_archived', 'created_at', 'updated_at']