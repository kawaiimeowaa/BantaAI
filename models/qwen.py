import json
import torch

from pathlib import Path
from transformers import AutoModelForCausalLM, AutoTokenizer


class QwenEngine:
    def __init__(self):

        # Название модели
        self.model_name = "Qwen/Qwen3-4B"

        # Загрузка токенизатора
        self.tokenizer = AutoTokenizer.from_pretrained(
            self.model_name
        )

        # Загрузка модели
        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_name,
            dtype=torch.bfloat16,
            device_map="auto",
            use_kernels=False
        )

        # Корневая директория проекта
        root_path = Path(__file__).resolve().parent.parent

        # Профиль пользователя
        with open(root_path / "config/user.json", "r", encoding="utf-8") as file:
            user = json.load(file)

        # Личность Банты
        with open(root_path / "config/persona.txt", "r", encoding="utf-8") as file:
            persona = file.read()

        interests = ", ".join(user["interests"])
        philosophy = ", ".join(user["philosophy"])

        # Системный промпт
        self.system_prompt = f"""
            {persona}

            User profile:
            - Name: {user["name"]}
            - Age: {user["age"]}
            - Language: {user["language"]}
            - Interests: {interests}
            - Philosophy: {philosophy}

            Respond in the user's preferred language.
            Consider the user's interests when relevant.
            """

        # Кратковременная память
        self.messages = [
            {"role": "system", "content": self.system_prompt}
        ]

    def generate_response(self, user_text):

        # Сохраняем сообщение пользователя
        self.messages.append({
            "role": "user",
            "content": user_text
        })

        # шаблон диалога
        text = self.tokenizer.apply_chat_template(
            self.messages,
            tokenize=False,
            add_generation_prompt=True,
            enable_thinking=False
        )

        # Токенизация
        inputs = self.tokenizer(
            text,
            return_tensors="pt",
            add_special_tokens=False
        )

        # Перенос тензоров на устройство модели
        inputs = inputs.to(self.model.device)

        # Генерация ответа
        with torch.inference_mode():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=1000
            )

        # Декодирование ответа
        assistant_text = self.tokenizer.decode(
            outputs[0][inputs["input_ids"].shape[1]:],
            skip_special_tokens=True
        )

        # Сохраняем ответ в памяти
        self.messages.append({
            "role": "assistant",
            "content": assistant_text
        })

        return assistant_text

    def reset_chat(self):
        self.messages = [
            {"role": "system", "content": self.system_prompt}
        ]
