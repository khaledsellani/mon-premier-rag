import os
import json
from groq import Groq
from dotenv import load_dotenv

load_dotenv()


class Moderator:

    def __init__(self):
        self.client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        with open("prompts/moderator_prompt.txt", "r", encoding="utf-8") as f:
            self.system_prompt = f.read()

    def moderate(self, question):
        response = self.client.chat.completions.create(
            model="openai/gpt-oss-safeguard-20b",
            messages=[
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": question}
            ],
            response_format={"type": "json_object"}
        )

        raw_content = response.choices[0].message.content
        result = json.loads(raw_content)

        return result   