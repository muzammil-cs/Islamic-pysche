from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from content.models import Category, Article
from assessments.models import Assessment

User = get_user_model()

class Command(BaseCommand):
    help = 'Seeds the database with initial data'

    def handle(self, *args, **options):
        self.stdout.write('Seeding data...')

        # 1. Create Users
        if not User.objects.filter(email='admin@example.com').exists():
            User.objects.create_superuser('admin@example.com', 'adminpass', first_name='Admin', last_name='User')
            self.stdout.write('Created superuser: admin@example.com')
        
        if not User.objects.filter(email='user@example.com').exists():
            User.objects.create_user('user@example.com', 'userpass', first_name='Normal', last_name='User')
            self.stdout.write('Created normal user: user@example.com')

        # 2. Create Content Categories
        categories = ['Faith', 'Anxiety', 'Depression', 'Family', 'Relationships']
        for cat_name in categories:
            Category.objects.get_or_create(name=cat_name, slug=cat_name.lower())
        self.stdout.write(f'Created {len(categories)} categories')

        # 3. Create GAD-7 Assessment
        gad7_questions = [
            {"text": "Feeling nervous, anxious, or on edge", "options": [{"text": "Not at all", "score": 0}, {"text": "Several days", "score": 1}, {"text": "More than half the days", "score": 2}, {"text": "Nearly every day", "score": 3}]},
            {"text": "Not being able to stop or control worrying", "options": [{"text": "Not at all", "score": 0}, {"text": "Several days", "score": 1}, {"text": "More than half the days", "score": 2}, {"text": "Nearly every day", "score": 3}]}
        ]
        gad7_rules = [
            {"min": 0, "max": 4, "text": "Minimal anxiety", "guidance": "You are doing well. Keep up your prayers and dhikr."},
            {"min": 5, "max": 9, "text": "Mild anxiety", "guidance": "Consider reciting Dua for anxiety and regular exercise."},
            {"min": 10, "max": 14, "text": "Moderate anxiety", "guidance": "It is recommended to speak to a counselor alongside spiritual practices."},
            {"min": 15, "max": 21, "text": "Severe anxiety", "guidance": "Please seek professional help immediately. Remember Allah is with the patient."}
        ]
        
        Assessment.objects.update_or_create(
            title="GAD-7 Anxiety Screening",
            defaults={
                "assessment_type": Assessment.Type.GAD7,
                "description": "A standard screening tool for Generalized Anxiety Disorder.",
                "questions": gad7_questions,
                "interpretation_rules": gad7_rules
            }
        )
        self.stdout.write('Created GAD-7 Assessment')

        self.stdout.write(self.style.SUCCESS('Database seeded successfully!'))
