import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

client = Groq(api_key=api_key)

def generate_questions(context, marks, count):
    prompt = f"""
    Based on the following content, generate {count} {marks}-mark questions.

    Content:
    {context}

    CRITICAL INSTRUCTIONS:
    1. Do NOT include ANY numbers or bullet points before the questions (e.g. no "1.", "2.", "-", etc). Start exactly with the text.
    2. If marks=16, make sure each question is comprehensive and implicitly or explicitly worth 16 marks. Do NOT append "(8 marks)" or any other marking text to the end of the question.
    3. Return EACH question on a NEW LINE.
    """

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": "You are an academic question paper generator."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.7
    )

    return response.choices[0].message.content