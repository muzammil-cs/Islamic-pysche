from django.core.management.base import BaseCommand
from ai_engine.vector_store import VectorStore
import shutil
import os
import logging

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Clears the ChromaDB vector store.'

    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING('Clearing Vector Store...'))
        
        # Method 1 skipped: VectorStore instantiation locks the DB file in the same process, causing 'readonly database' errors
        # when IngestionService tries to write later. Also reset() is disabled by default.
        # try:
        #     store = VectorStore()
        #     if store.client:
        #         store.client.reset() 
        #         self.stdout.write(self.style.SUCCESS("ChromaDB client.reset() called."))
        #     else:
        #         self.stdout.write("ChromaDB client not initialized.")
        # except Exception as e:
        #     self.stdout.write(self.style.ERROR(f"Error resetting via client: {e}"))

        # Method 2: Manual Deletion of Directory ensure it's gone
        # Match VectorStore logic: 2 levels up from backend/ai_engine/management/commands/clear_vector_store.py?
        # No, clear_vector_store is at: backend/ai_engine/management/commands/clear_vector_store.py
        # VectorStore is at: backend/ai_engine/vector_store.py
        # VectorStore uses: dirname(dirname(__file__)) -> backend/ai_engine -> backend
        # So we need to target backend/chroma_db
        
        current_file_path = os.path.abspath(__file__)
        # current: .../backend/ai_engine/management/commands/clear_vector_store.py
        # up 1: commands
        # up 2: management
        # up 3: ai_engine
        # up 4: backend
        
        root_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(current_file_path)))))
        # Wait, previous code used 5 levels?
        # up 1=commands, 2=management, 3=ai_engine, 4=backend, 5=project_root?
        # If project root is Islamic-pysche, then backend is a subdir.
        
        # We want to be in 'backend' dir.
        # backend_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(current_file_path))))
        
        # chroma_path = os.path.join(backend_dir, 'chroma_db')
        # MATCH vector_store.py: base_dir = .../backend
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(current_file_path)))))
        chroma_path = os.path.join(base_dir, "chroma_db_local")
        
        if os.path.exists(chroma_path):
            try:
                # Can't remove the directory itself if it's a mount point.
                # Remove contents instead.
                for filename in os.listdir(chroma_path):
                    file_path = os.path.join(chroma_path, filename)
                    try:
                        if os.path.isfile(file_path) or os.path.islink(file_path):
                            os.unlink(file_path)
                        elif os.path.isdir(file_path):
                            shutil.rmtree(file_path)
                    except Exception as e:
                         self.stdout.write(self.style.ERROR(f'Failed to delete {file_path}. Reason: {e}'))
                self.stdout.write(self.style.SUCCESS(f"Cleared contents of: {chroma_path}"))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"Failed to clear vector store directory {chroma_path}: {e}"))
        else:
            self.stdout.write(f"Directory {chroma_path} does not exist.")

        # Clear fallback file
        fallback_file = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 
            'data', 'vector_store_fallback.json'
        )
        if os.path.exists(fallback_file):
             os.remove(fallback_file)
             self.stdout.write(self.style.SUCCESS("Deleted fallback JSON file."))

        self.stdout.write(self.style.SUCCESS('Vector Store Cleared Successfully.'))
