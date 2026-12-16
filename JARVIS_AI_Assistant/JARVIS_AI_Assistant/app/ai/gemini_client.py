from google import genai
from google.genai import types
from app.core.config import GEMINI_API_KEY, GEMINI_MODEL, SYSTEM_PROMPT

class GeminiClient:
    def __init__(self):
        if not GEMINI_API_KEY:
            raise RuntimeError("Gemini API key is missing. Add GEMINI_API_KEY to your .env file.")
        self.client = genai.Client(api_key=GEMINI_API_KEY)
        self.history = []

    def ask(self, prompt, on_chunk=None):
        contents = self.history + [types.Content(role="user", parts=[types.Part(text=prompt)])]
        response_text = []
        stream = self.client.models.generate_content_stream(
            model=GEMINI_MODEL,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                temperature=0.7,
            ),
        )
        for chunk in stream:
            piece = getattr(chunk, "text", None)
            if piece:
                response_text.append(piece)
                if on_chunk:
                    on_chunk(piece)
        answer = "".join(response_text).strip()
        self.history.extend([
            types.Content(role="user", parts=[types.Part(text=prompt)]),
            types.Content(role="model", parts=[types.Part(text=answer)]),
        ])
        # Keep a bounded context window.
        self.history = self.history[-20:]
        return answer
