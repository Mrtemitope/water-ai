# app/services/voice_service.py
import os
import httpx
from fastapi import UploadFile

class VoiceService:
    def __init__(self):
        # Ensure your .env has GROQ_API_KEY=your_key_here
        self.api_key = os.getenv("GROQ_API_KEY")
        self.url = "https://api.groq.com/openai/v1/audio/transcriptions"
        
        if not self.api_key:
            print("WARNING: GROQ_API_KEY is not set in environment variables.")

    async def transcribe(self, file: UploadFile, user_context: str = ""):
        """
        The Visionary Way: Transcribes audio using high-speed Whisper-large-v3-turbo.
        Includes a Dynamic Ego Layer to sharpen accuracy based on the user's profile
        while maintaining global multi-language support.
        """
        try:
            # Read the binary audio data
            audio_data = await file.read()
            
            if not audio_data:
                return "Error: No audio data received."

            # Universal Technical Baseline + Dynamic User Identity Context
            # This "primes" the AI to be sharp for everyone but precise for the specific user
            base_prompt = "A professional and natural conversation about technology, AI orchestration, and software development."
            full_prompt = f"{base_prompt} {user_context}".strip()

            # Prepare the request
            files = {"file": (file.filename, audio_data, file.content_type)}
            
            # We omit the 'language' field to allow Whisper to auto-detect any language (Multi-Language Support)
            data = {
                "model": "whisper-large-v3-turbo",
                "prompt": full_prompt,
                "temperature": 0.0 # Lowest temperature for maximum focus and accuracy
            }
            
            headers = {"Authorization": f"Bearer {self.api_key}"}

            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(self.url, files=files, data=data, headers=headers)
                
                if response.status_code == 200:
                    return response.json().get("text", "")
                else:
                    print(f"Groq API Error: {response.status_code} - {response.text}")
                    return f"Transcription error: {response.text}"
        
        except Exception as e:
            print(f"Voice Service Exception: {e}")
            return f"Service Error: {str(e)}"
        finally:
            # Reset file pointer for potential future reads
            await file.seek(0)

# CRITICAL: Export the instance for app/main.py
voice_service = VoiceService()

print("✅ Water AI: Voice Service Initialized (Dynamic Ego Layer Enabled)")