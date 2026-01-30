#!/usr/bin/env python
"""
Simple Gemini API Connection Test
Tests basic connectivity to Google Gemini API
"""
import os
import sys
from pathlib import Path

# Add backend to path
backend_dir = Path(__file__).resolve().parent
sys.path.insert(0, str(backend_dir))

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

def test_gemini_connection():
    print("=" * 60)
    print("GEMINI API CONNECTION TEST")
    print("=" * 60)
    
    api_key = os.getenv('GEMINI_API_KEY')
    model = os.getenv('GEMINI_MODEL', 'gemini-3-flash-preview')
    
    if not api_key:
        print("❌ ERROR: GEMINI_API_KEY not found in environment variables")
        print("Please check your .env file")
        return False
    
    print(f"\n✓ API Key found: {api_key[:20]}...")
    print(f"✓ Model: {model}")
    
    try:
        from google import genai
        print("✓ google-genai package imported successfully")
    except ImportError as e:
        print(f"❌ ERROR: Failed to import google-genai package")
        print(f"   {e}")
        print("\nPlease install it with: pip install google-genai")
        return False
    
    try:
        print("\n" + "-" * 60)
        print("Testing Gemini API connection...")
        print("-" * 60)
        
        client = genai.Client(api_key=api_key)
        
        response = client.models.generate_content(
            model=model,
            contents="Hello, please confirm you can respond with a brief greeting."
        )
        
        print("✓ Connection successful!")
        print("\n" + "=" * 60)
        print("RESPONSE FROM GEMINI:")
        print("=" * 60)
        print(response.text)
        print("=" * 60)
        
        return True
        
    except Exception as e:
        print(f"❌ ERROR: Failed to connect to Gemini API")
        print(f"   {type(e).__name__}: {e}")
        return False

if __name__ == "__main__":
    success = test_gemini_connection()
    sys.exit(0 if success else 1)
