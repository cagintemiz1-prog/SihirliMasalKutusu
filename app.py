!pip install --upgrade typer click gradio huggingface_hub gTTS edge-tts
import gradio as gr
from huggingface_hub import InferenceClient
import time
import base64
import uuid
import re
import edge_tts
from gtts import gTTS
from google.colab import userdata

# --- Güvenlik: Şifreyi Colab Kasasından (Secrets) Çekiyoruz ---
API_TOKEN = userdata.get('HF_TOKEN')
client = InferenceClient(token=API_TOKEN)

def image_to_base64_uri(image_path):
    with open(image_path, "rb") as f:
        encoded = base64.b64encode(f.read()).decode("utf-8")
    return f"data:image/jpeg;base64,{encoded}"

async def generate_story_from_image(image, genre):
    # --- 1. Aşama: Görsel Analizi ---
    caption = ""
    image_uri = image_to_base64_uri(image)
    for attempt in range(3):
        try:
            completion = client.chat.completions.create(
                model="zai-org/GLM-4.5V",
                messages=[{"role": "user", "content": [
                    {"type": "text", "text": "Describe this image in one short sentence, in English."},
                    {"type": "image_url", "image_url": {"url": image_uri}}
                ]}],
            )
            caption = completion.choices[0].message.content
            break
        except Exception as e:
            if attempt == 2:
                return f"Görsel modeli çalıştırılamadı. Hata: {str(e)}", "", None
            time.sleep(5)

    # --- 2. Aşama: Hikaye Üretimi (Çocuklar İçin ve Uzun Format) ---
    prompt = (
        f"Based on this image description: '{caption}', write a highly creative, detailed, "
        f"and engaging {genre} story specifically designed for children. "
        f"The narrative MUST be pedagogically appropriate, gentle, educational, and free of any scary elements. "
        f"Make the story very long and descriptive (spanning multiple paragraphs) so it takes about 5 to 6 minutes to read aloud. "
        f"The story MUST be written in Turkish. Story:"
    )
    story = ""
    for attempt in range(3):
        try:
            completion = client.chat.completions.create(
                model="deepseek-ai/DeepSeek-V3-0324",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=2000,
            )
            story = completion.choices[0].message.content
            break
        except Exception as e:
            if attempt == 2:
                return caption, f"Hikaye modeli yüklenemedi. Hata: {str(e)}", None
            time.sleep(5)

    # --- 3. Aşama: Metin Temizleme ---
    clean_story = re.sub(r'[*_#~`]', '', story)

    unique_id = str(uuid.uuid4())[:6]
    audio_path = f"hikaye_sesi_{unique_id}.mp3"

    # --- 4. Aşama: Doğal ve Çocuklara Uygun Ses Üretimi ---
    try:
        communicate = edge_tts.Communicate(clean_story, "tr-TR-EmelNeural", rate="-5%", pitch="+10Hz")
        await communicate.save(audio_path)

    except Exception as e:
        print("Edge TTS HATASI (gTTS'e düşülüyor):", repr(e))
        try:
            tts = gTTS(text=clean_story, lang="tr")
            tts.save(audio_path)
        except Exception as e2:
            return caption, str(story) + f"\n\n(Ses hiçbir yöntemle üretilemedi: {str(e2)})", None

    return caption, story, audio_path

# --- 5. Aşama: Arayüz, Türler ve Tasarım Ayarları ---
all_genres = [
    "Masal (Fairytale)", "Bilim Kurgu (Sci-Fi)", "Macera (Adventure)",
    "Fantastik (Fantasy)", "Komedi (Comedy)", "Tarihi Kurgu (Historical Fiction)"
]

# CSS KULLANMADAN DOĞRUDAN TEMA AYARLARI (Sorunu çözen kısım burasıdır)
ozel_tema = gr.themes.Soft(
    primary_hue="blue",
    neutral_hue="slate",
    font=["sans-serif"]
).set(
    body_background_fill="#FFF0F5",           # Arka plan pastel pembe
    body_text_color="#2980B9",                # Ana yazılar çelik mavisi
    block_background_fill="#FFFFFF",          # Resim ve yazı kutularının içi bembeyaz ve temiz
    block_label_text_color="#2980B9",         # Kutu başlıkları çelik mavisi
    button_primary_background_fill="#2980B9", # Submit butonu rengi
    button_primary_text_color="#FFFFFF"       # Submit butonu yazısı beyaz
)

# Not: CSS komutunu tamamen kaldırdık.
interface = gr.Interface(
    fn=generate_story_from_image,
    inputs=[
        gr.Image(type="filepath", label="Bir Fotoğraf Yükle"),
        gr.Dropdown(choices=all_genres, label="Hikaye Türünü Seç", value="Masal (Fairytale)")
    ],
    outputs=[
        gr.Textbox(label="Modelin Gördüğü (Görsel Analizi)"),
        gr.Textbox(label="Üretilen Hikaye"),
        gr.Audio(label="Hikayeyi Dinle (Masalcı Sesi)")
    ],
    title="Sihirli Masal Kutusu: Fotoğrafını Yükle, Hikayeni Dinle",
    description="Görüntüyü analiz eder, çocuklar için uygun, uzun ve eğitici bir hikaye yazar; ardından doğal insan sesiyle okur.",
    theme=ozel_tema
)

interface.launch(debug=True)
