from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from .models import Assessment, AssessmentResult
from .serializers import AssessmentSerializer, AssessmentResultSerializer

class AssessmentViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Assessment.objects.all()
    serializer_class = AssessmentSerializer
    permission_classes = [permissions.IsAuthenticated]

class AssessmentResultViewSet(viewsets.ModelViewSet):
    serializer_class = AssessmentResultSerializer
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ['get', 'post', 'head']

    def get_queryset(self):
        return AssessmentResult.objects.filter(user=self.request.user).order_by('-completed_at')

    def perform_create(self, serializer):
        assessment = serializer.validated_data['assessment']
        answers = serializer.validated_data['answers']
        
        # Calculate score
        total_score = 0
        
        # Create a lookup for answers
        # Assuming answers is a list of {question_index: int, option_index: int} or similar
        # For simplicity in MVP, let's assume valid input matching questions order
        try:
             # questions is list of {text, options: [{text, score}]}
            questions = assessment.questions
            
            for i, ans in enumerate(answers):
                # Answer format: {"index": 0, "value": 1} # value is option index
                q_idx = ans.get('index')
                opt_idx = ans.get('value')
                
                if q_idx is not None and 0 <= q_idx < len(questions):
                    options = questions[q_idx].get('options', [])
                    if opt_idx is not None and 0 <= opt_idx < len(options):
                        total_score += options[opt_idx].get('score', 0)
        except Exception:
            # Fallback or log error
            pass

        # Interpret Score
        interpretation = "Analysis pending."
        rules = assessment.interpretation_rules # List of {min, max, text}
        for rule in rules:
            if rule.get('min') <= total_score <= rule.get('max'):
                interpretation = rule.get('text')
                break
        
        serializer.save(user=self.request.user, total_score=total_score, interpretation=interpretation)
