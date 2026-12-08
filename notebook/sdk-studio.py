from openai import OpenAI

with OpenAI(api_key=studio_key(), base_url=STUDIO, max_retries=0, timeout=60) as client:
    sdk_studio = client.chat.completions.create(
        model=STUDIO_MODEL,
        messages=[{"role": "user", "content": prompt}],
    )
    print("OpenAI SDK → AI Studio:", sdk_studio.choices[0].message.content)
