# Этот файл будет отвечать за взаимодействие банты с Qwen
import json
import torch
from transformers import AutoModelForCausalLM # Класс для загрузки авторегрессионных языковых моделей
from transformers import AutoTokenizer # Класс для загрузки токенизаторов

model_name = "Qwen/Qwen3-4B"
# Загружаем токенизатор модели
tokenizer = AutoTokenizer.from_pretrained(model_name)

# Загружаем архитектуру и обученные веса модели
model = AutoModelForCausalLM.from_pretrained(model_name, dtype=torch.bfloat16, device_map="auto", use_kernels=False)
# json и личность юреза
with open("config/user.json", "r", encoding="utf-8") as file:
    user = json.load(file)
# личность банты
with open("config/persona.txt", "r", encoding="utf-8") as file:
    persona = file.read()

interests = ", ".join(user["interests"])
philosophy = ", ".join(user["philosophy"])

# Общий промпт для Банты
system_prompt = f"""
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

messages = [
    {"role": "system", "content": system_prompt}
]

while True:
    # текст пользователя
    userText = input("Вы: ")

    if userText == "exit":
        break

    # Формируем сообщения диалога
    # system — инструкции и характер Banta
    # user — сообщение пользователя
    messages.append({
        "role": "user",
        "content": userText
    })
    # Преобразуем список сообщений в текстовый формат, который понимает модель Qwen
    text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True, enable_thinking=False)

    # Преобразуем текст в тензоры PyTorch
    inputs = tokenizer(text, return_tensors="pt", add_special_tokens=False)


    # Переносим входные тензоры на устройство модели
    inputs = inputs.to(model.device) # Переносим входные тензоры на устройство, на котором находится модель.
    # Генерируем не более 1000 новых токенов
    outputs = model.generate(**inputs, max_new_tokens=1000)

    # Декодируем ответ модели
    assistantText = tokenizer.decode(outputs[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True)

    # Сохраняем ответ Банты в памяти
    messages.append({"role": "assistant",
             "content": assistantText
        })

    # Выводим ответ в терминал
    print(f"Банта: {assistantText}")
