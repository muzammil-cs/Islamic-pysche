from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from datetime import timedelta
from .models import MoodEntry
from .serializers import MoodEntrySerializer

class MoodEntryViewSet(viewsets.ModelViewSet):
    serializer_class = MoodEntrySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return MoodEntry.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=False, methods=['get'])
    def stats(self, request):
        """
        Return mood stats for the last 7 and 30 days.
        """
        user = request.user
        now = timezone.now()
        last_7_days = now - timedelta(days=7)
        last_30_days = now - timedelta(days=30)

        entries_7 = MoodEntry.objects.filter(user=user, created_at__gte=last_7_days)
        entries_30 = MoodEntry.objects.filter(user=user, created_at__gte=last_30_days)
        
        # Simple aggregation for now, can be expanded with more complex math/grouping
        def calculate_avg(entries):
            if not entries:
                return 0
            return sum([e.score for e in entries]) / len(entries)

        return Response({
            "last_7_days": {
                "count": entries_7.count(),
                "average_score": round(calculate_avg(entries_7), 2)
            },
            "last_30_days": {
                "count": entries_30.count(),
                "average_score": round(calculate_avg(entries_30), 2)
            }
        })
