from django.core.management.base import BaseCommand
from ai_engine.ingestion import IngestionService
import os

class Command(BaseCommand):
    help = 'Ingests JSON content from the data directory into ChromaDB'

    def handle(self, *args, **options):
        # Assuming data dir is at root of project
        # In Docker, we map backend/../data to /app/../data?
        # Actually in docker-compose.yml we map ./backend:/app. 
        # So data is at /app/../data which is /data if we map it properly.
        # Let's verify mapping. If not mapped, we might need to find it.
        # But wait, in local dev, backend is in /home/muzammil/IslamicPsyche/backend
        # data is in /home/muzammil/IslamicPsyche/data
        # So relative path is ../data
        
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
        # base_dir is /app (if in docker) or /backend (if local)
        # Actually structure: backend/core/management/commands/ingest_content.py
        # os.dirname * 4 -> backend/
        
        # If running in Docker, we need to ensure 'data' is accessible.
        # Check docker-compose.yml in a moment. For now assume it's at '../data' relative to 'backend'
        
        data_dir = os.path.join(base_dir, '..', 'data')
        
        # Resolve absolute path
        data_dir = os.path.abspath(data_dir)
        
        self.stdout.write(f"Looking for data in: {data_dir}")
        
        if not os.path.exists(data_dir):
            self.stdout.write(self.style.ERROR(f"Data directory not found at {data_dir}"))
            return

        service = IngestionService()
        count = service.ingest_directory(data_dir)
        
        self.stdout.write(self.style.SUCCESS(f"Successfully ingested {count} documents"))
