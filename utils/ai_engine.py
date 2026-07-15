import google.generativeai as genai
import json
import os
from flask import current_app
from pypdf import PdfReader
from pptx import Presentation

class AIEngine:
    @staticmethod
    def extract_text_from_file(file_path):
        """Extracts text content from various academic multimedia file structures."""
        ext = os.path.splitext(file_path)[1].lower()
        extracted_text = ""
        
        try:
            if ext == '.pdf':
                reader = PdfReader(file_path)
                for page in reader.pages:
                    extracted_text += page.extract_text() or ""
            elif ext in ['.pptx', '.ppt']:
                prs = Presentation(file_path)
                for slide in prs.slides:
                    for shape in slide.shapes:
                        if hasattr(shape, "text"):
                            extracted_text += shape.text + "\n"
            elif ext in ['.txt', '.csv']:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    extracted_text = f.read()
            else:
                # Fallback descriptor context node for non-text items (Videos/Images)
                return f"[Multimedia Object Node Reference: {os.path.basename(file_path)}]"
        except Exception as e:
            return f"Extraction exception error: {str(e)}"
            
        return extracted_text.strip()

    @staticmethod
    def generate_quiz_from_text(text_content, difficulty, subject_name, attachment_path=None):
        """Connects to Google Generative AI to compile fully structured study quizzes."""
        api_key = current_app.config.get('GEMINI_API_KEY')
        if not api_key:
            return {"error": "Gemini API key is not configured in environment variables."}
        
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        # 1. Process local file data streams if an attachment exists
        file_extracted_context = ""
        uploaded_media_ref = None
        
        if attachment_path and os.path.exists(attachment_path):
            ext = os.path.splitext(attachment_path)[1].lower()
            # If it's a structural image or video vector, pass it directly to multimodal nodes
            if ext in ['.jpg', '.jpeg', '.png', '.mp4', '.mpeg']:
                try:
                    uploaded_media_ref = genai.upload_file(path=attachment_path)
                except Exception:
                    pass
            else:
                file_extracted_context = AIEngine.extract_text_from_file(attachment_path)

        # 2. Compile an advanced comprehensive evaluation prompt matrix
        prompt = f"""
        You are an expert academic evaluator. Generate a comprehensive examination quiz based on the provided resources.
        
        Subject Area Track: {subject_name}
        Target Difficulty Level: {difficulty}
        Typed Reference Text Context: {text_content}
        Extracted Document Context Elements: {file_extracted_context}
        
        You MUST respond with a single, valid JSON object matching exactly this structure:
        {{
            "title": "AI Assessment Matrix - {subject_name}",
            "questions": [
                {{
                    "id": 1,
                    "type": "mcq",
                    "question_text": "Question text here?",
                    "options": ["Option A", "Option B", "Option C", "Option D"],
                    "correct_answer": "Option A"
                }}
            ]
        }}
        Do not wrap the response in markdown code blocks like ```json. Output raw JSON only.
        """
        
        try:
            # Route payload processing through multimodal pipelines or standard prompts
            contents = [uploaded_media_ref, prompt] if uploaded_media_ref else [prompt]
            response = model.generate_content(contents)
            
            cleaned_response = response.text.strip()
            if cleaned_response.startswith("```json"):
                cleaned_response = cleaned_response.split("```json")[1].split("```")[0].strip()
            elif cleaned_response.startswith("```"):
                cleaned_response = cleaned_response.split("```")[1].split("```")[0].strip()
                
            quiz_data = json.loads(cleaned_response)
            return quiz_data
        except Exception as e:
            return {"error": f"AI Engine execution anomaly: {str(e)}"}