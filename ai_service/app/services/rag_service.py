import openai
from pinecone import Pinecone
from ..core.config import settings
from ..models.chat import Source

class RAGService:
    def __init__(self):
        self.client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
        try:
            self.pc = Pinecone(api_key=settings.PINECONE_API_KEY)
            self.index = self.pc.Index(settings.INDEX_NAME)
        except Exception:
            self.pc = None
            self.index = None

    def retrieve_context(self, query: str) -> str:
        if not self.index:
            return "Knowledge base unavailable (Configuration missing)."
        
        try:
            # Generate embedding
            emb_response = self.client.embeddings.create(
                model="text-embedding-ada-002",
                input=query
            )
            embedding = emb_response.data[0].embedding
            
            # Query Pinecone
            matches = self.index.query(
                vector=embedding, 
                top_k=3, 
                include_metadata=True
            )
            
            contexts = [m.metadata['text'] for m in matches.matches if 'text' in m.metadata]
            return "\n\n".join(contexts) if contexts else "No specific knowledge found."
        except Exception as e:
            return f"Error retrieving context: {str(e)}"

    def generate_response(self, query: str, context: str) -> str:
        system_prompt = """
        You are a compassionate AI assistant for an Islamic Mental Wellness platform.
        Combine psychological support with Islamic teachings.
        Do NOT give fatwas.
        Do NOT diagnose medical conditions.
        If the user seems suicidal, alert them to seek immediate help using international helplines.
        Always cite sources if provided in the context.
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Context: {context}\n\nUser: {query}"}
                ],
                temperature=0.7
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"I am currently unable to process your request. Error: {str(e)}"

rag_service = RAGService()
