import os
import logging
from django.core.management.base import BaseCommand
from django.core.management import call_command
from ai_engine.ingestion import IngestionService

class Command(BaseCommand):
    help = 'Ingest RAG content from JSON files into the configured vector store. CLEARS DB FIRST.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--path', 
            type=str, 
            help='Path to the directory or file to ingest',
            default=None 
        )
        parser.add_argument(
            '--no-clear',
            action='store_true',
            help='Skip clearing the vector database before ingestion'
        )

    def handle(self, *args, **options):
        path = options['path']
        no_clear = options['no_clear']
        logger = logging.getLogger(__name__)

        if not path:
             # structure: backend/ai_engine/management/commands/ingest_rag.py
             # 1=commands, 2=management, 3=ai_engine, 4=backend, 5=root
             current_file_path = os.path.abspath(__file__)
             root_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(current_file_path)))))
             path = os.path.join(root_dir, 'data')
        
        self.stdout.write(self.style.SUCCESS(f'Target Ingestion Path: {path}'))
        
        # 1. Clear Data
        if not no_clear:
            self.stdout.write(self.style.WARNING('Clearing existing Vector Store...'))
            try:
                call_command('clear_vector_store')
                self.stdout.write(self.style.SUCCESS('Vector Store cleared.'))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'Failed to clear vector store: {e}'))
                return

        # 2. Ingest Data
        service = IngestionService()
        
        if os.path.isfile(path):
            count = service.process_file(path)
            self.stdout.write(self.style.SUCCESS(f'Successfully ingested {count} documents from file.'))
        elif os.path.isdir(path):
            count = service.ingest_directory(path)
            self.stdout.write(self.style.SUCCESS(f'Successfully ingested {count} documents from directory.'))
        else:
            self.stdout.write(self.style.ERROR(f'Path not found: {path}'))
