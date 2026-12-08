final = model_exchange(route, 2, url, second_body, **settings)
print("Ответ модели:", final["choices"][0]["message"]["content"])
