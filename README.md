# Sihirli Masal Kutusu (VisioStory) 🪄

**BTK Akademi · Antalya — Büyük Dil Modelleri (LLMs) Tabanlı Uygulama Geliştirme Atölyesi**

Bu proje, çocukların eğitiminde ve gelişiminde görsel materyalleri etkileşimli hale getirmeyi amaçlayan bir yapay zeka aracıdır. Kullanıcıların yüklediği herhangi bir görseli analiz ederek, o görseldeki unsurlara dayalı, çocuk psikolojisine uygun ve eğitici uzun bir masal üretir. Ardından bu masalı doğal bir insan sesiyle seslendirir.

## 🚀 Kurulum ve Kullanım

Bu projeyi kendi ortamınızda (örneğin Google Colab'de) çalıştırmak için:

1. Bu depodaki `app.py` dosyasının içindeki kodları kopyalayın.
2. Google Colab'de yeni bir not defteri açıp kodları yapıştırın.
3. İlk hücrede gerekli kütüphaneleri indirin:
   `!pip install gradio huggingface_hub gTTS edge-tts`
4. Colab'in "Secrets" (Gizli veriler) kısmına `HF_TOKEN` adıyla kendi Hugging Face şifrenizi ekleyin.
5. Kodu çalıştırın! Size verilen `gradio.live` linki ile uygulamaya erişebilirsiniz.

## 🛠 Kullanılan Teknolojiler
* **Python** & **Gradio** (Arayüz)
* **Hugging Face Inference API**
* **VLM (Görsel Analiz):** `zai-org/GLM-4.5V`
* **LLM (Metin Üretimi):** `deepseek-ai/DeepSeek-V3-0324`
* **Ses Sentezi:** `edge-tts` (Microsoft Neural)
