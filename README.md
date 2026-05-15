# ikas AI Growth Engineer — Case Study

**Geliştirici:** Mustafa Murat Hazneci

---

## Proje Özeti

Bu proje, ikas platformunun kullanıcı davranışlarını analiz ederek aşağıdaki soruları yanıtlamayı amaçlamaktadır:

- Hangi kullanıcılar ödeme yapacak?
- Hangi kullanıcılar platformu terk edecek (churn riski)?
- Hangi kullanıcılara upselling yapılabilir?

Kullanıcı event verileri ve profil bilgileri birleştirilerek makine öğrenmesi modelleri eğitilmiş, kullanıcılar segmentlere ayrılmış ve sonuçlar interaktif bir dashboard üzerinden sunulmuştur.

---

## Proje Yapısı

ikas_case/
├── Ikas_Case_study_Mustafa_Murat_Hazneci.ipynb  ← Ana notebook
├── dashboard.py                                  ← Streamlit dashboard
├── user_segments.csv                             ← Segmentlenmiş kullanıcılar
├── requirements.txt                              ← Gerekli kütüphaneler
├── .env                                          ← API key (paylaşılmaz)
├── .streamlit/
│   └── config.toml                               ← Dashboard tema ayarları
└── README.md



## Veri Seti

İki CSV dosyası kullanılmıştır:

**advanced_user_events_with_uuid.csv**
- 2817 event kaydı
- Kolonlar: user_id, event_type, timestamp
- Event türleri: login, logout, checkout_start, payment_success, feature_click, trial_extension

**advanced_user_profiles_with_uuid.csv**
- 100 kullanıcı kaydı
- Kolonlar: user_id, plan_type, country, device_type, industry
- Eksik değer ve duplicate bulunmamaktadır

---

## Uygulanan Adımlar

### 1. Veri Birleştirme
Ham event verisi ve profil verisi user_id üzerinden birleştirilmiştir. Her kullanıcı için event sayıları pivot table ile hesaplanmıştır.

### 2. Feature Engineering
Makine öğrenmesi modelleri için aşağıdaki özellikler türetilmiştir:

| Feature | Açıklama |
|---------|----------|
| engagement_score | login + feature_click×2 + checkout_start×3 |
| payment_ratio | payment_success / total_events |
| checkout_conversion | payment_success / checkout_start |
| days_since_last_activity | Son aktiviteden geçen gün sayısı |
| is_active_user | total_events > medyan ise 1 |

### 3. Label Engineering

**High Value:**
İlk yaklaşımda "hiç ödeme yaptı mı?" mantığı kullanıldı. Ancak 100 kullanıcının 99'u en az bir kez ödeme yapmış olduğundan bu label anlamsız kaldı. Güncellenen yaklaşımda %75 quantile eşiği kullanılarak top %25 ödeme yapan kullanıcılar High Value olarak etiketlendi.

**Churn Risk:**
İlk yaklaşımda sadece inaktivite süresi kullanıldı ancak dataset'te hiç churn kullanıcısı oluşmadı. Güncellenen yaklaşımda davranış kombinasyonu kullanıldı: düşük login (≤4) + düşük ödeme (≤3) + uzun süredir pasiflik (>7 gün).

**Growth Potential:**
Yüksek engagement score'una sahip ancak düşük payment ratio'ya sahip kullanıcılar growth potential olarak etiketlendi. Platformu aktif kullanan ancak henüz yeterince monetize olmamış adaylardır.

### 4. Model Eğitimi

Üç farklı model karşılaştırıldı:

| Model | High Value Accuracy | Churn Accuracy | Growth Accuracy |
|-------|--------------------|--------------| ----------------|
| Logistic Regression | %90 | %100* | %85 |
| Random Forest | %90 | %100* | %95 |
| XGBoost | %95 | %100* | %100* |

*Churn Risk için test setinde pozitif örnek bulunamamıştır. Dataset küçüklüğünden (8 pozitif örnek) kaynaklanmaktadır. Daha büyük dataset ile daha güvenilir sonuçlar elde edilebilir.

Cross validation (5-fold) ile model güvenilirliği doğrulanmıştır.

### 5. KMeans Segmentasyon

Kullanıcılar 4 segmente ayrılmıştır:

| Segment | Kullanıcı Sayısı | Açıklama |
|---------|-----------------|----------|
| High Value | 11 | Yüksek ödeme oranı ve checkout conversion |
| Growth Potential | 32 | Aktif kullanım ancak düşük ödeme oranı |
| Medium Value | 7 | Orta düzey engagement ve ödeme |
| Churn Risk | 50 | Düşük engagement, uzun süredir pasif |

---

## Dashboard

Streamlit ile interaktif dashboard geliştirilmiştir. OpenAI GPT-4 entegrasyonu ile her kullanıcı için özelleştirilmiş satış stratejisi önerisi üretilmektedir.

**Dashboard özellikleri:**
- Segment özeti ve kullanıcı sayıları
- Bar chart ve pie chart ile segment dağılımı
- Kullanıcı bazlı detay görüntüleme
- GPT-4 ile AI strateji önerisi
- Segment bazlı filtreleme ve tablo görünümü

**Çalıştırmak için:**
```bash
pip install -r requirements.txt
streamlit run dashboard.py
```

---

## Otomasyon — n8n

n8n ile günlük otomatik pipeline kurulmuştur:
Her gün 09:00
↓
Google Drive'dan user_segments.csv indir
↓
Segment sayılarını hesapla
↓
Email/Webhook ile özet gönder


**Yaşanan Sorun:**
n8n Cloud üzerinde Gmail OAuth entegrasyonunda "Invalid OAuth URL" hatası alındı. Bu nedenle son adımda Gmail yerine Webhook kullanılarak pipeline test edildi ve doğrulandı.

**Test Sonucu (webhook.site üzerinden):**
```json
{
  "subject": "Daily User Segment Summary - May 15, 2026",
  "body": {
    "High Value": 11,
    "Growth Potential": 32,
    "Churn Risk": 50,
    "Medium Value": 7,
    "Total Users": 100
  }
}
```

Pipeline başarıyla çalışmaktadır. Gerçek ortamda Gmail veya SMTP entegrasyonu ile email gönderimine geçilebilir.

---

## Kullanılan Teknolojiler

- Python, Pandas, NumPy
- Scikit-learn, XGBoost
- Matplotlib, Seaborn
- Streamlit
- OpenAI GPT-4 API
- n8n (otomasyon)

---

## Kurulum

```bash
# Repoyu klonla
git clone https://github.com/MM-HAZNECI/ai-user-segmentation-pipeline.git
cd ikas-case

# Sanal ortam oluştur
python3 -m venv venv
source venv/bin/activate

# Bağımlılıkları yükle
pip install -r requirements.txt

# .env dosyası oluştur
echo "OPENAI_API_KEY=your_key_here" > .env

# Dashboard'u başlat
streamlit run dashboard.py
```

---

## Yapay Zeka Desteği Hakkında

Bu proje geliştirilirken ChatGPT ve Claude'dan yardım alınmıştır. Özellikle:

- Feature engineering kararları
- Segment yorumlaması
- Dashboard tasarımı

konularında domain/sektör bilgisi eksikliği nedeniyle yapay zeka destekli açıklamalar ve öneriler kullanılmıştır. Geriye kalan geliştirmeler kişi tarafından yapılmıştır.

---

## Teslim Edilen Dosyalar

- `Ikas_Case_study_Mustafa_Murat_Hazneci.ipynb` — Ana analiz notebook'u
- `dashboard.py` — Streamlit dashboard
- `user_segments.csv` — Segmentlenmiş kullanıcı listesi
- `README.md` — Bu dokümantasyon