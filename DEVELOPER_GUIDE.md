# Gelistirici Kilavuzu: YouTube Haber Ajani Nasil Calisiyor?

Bu belge, projeyi "kapagi acip icine bakmak isteyen" birine yoneliktir.
Kodlama-101 seviyesinden baslayarak, her dosyanin ne yaptigini ve programin
nasil calistigini adim adim aciklar.

---

## Buyuk Resim: Program Ne Yapiyor?

Programi bir **fabrika bant sistemi** gibi dusunebilirsiniz:

```mermaid
flowchart LR
    YT[YouTube API] -->|kanal listesi| YC[youtube_client.py]
    YC -->|altyazi| AI[ai_agent.py]
    AI -->|analiz JSON| DB[(SQLite<br/>agent_memory.db)]
    AI -->|gunluk sentez| RP[reporter.py]
    RP -->|markdown| AS[audio_service.py]
    AS -->|MP3 podcast| NT[notifier.py]
    RP -->|markdown| NT
    NT -->|rapor + ses| TG[Telegram Bot API]
```

1. YouTube'dan son videolarin listesini al (`youtube_client.py`)
2. Her videonun altyazisini indir ve metne cevir (yt-dlp + youtube_transcript_api fallback)
3. Metni Gemini'a gonder, analiz ettir (`ai_agent.py`, fallback model + retry)
4. Tum analizlerden bir rapor olustur (`reporter.py`) ve podcast'e cevir (`audio_service.py`, edge-tts)
5. Raporu ve podcast'i Telegram'a gonder (`notifier.py`, mesaj split + Markdown sanitize)

Her adim icin ayri bir **modul** (dosya) vardir. Simdi her birini inceleyelim.

---

## Dosya Dosya Aciklama

### `main.py` - Orkestra Sefi

Bu dosya programin giris noktasidir. Tek basina bir is yapmaz; diger modulleri
siraya koyar ve calistirir. Bir orkestra sefi gibi dusunun: muzigi kendisi
calmaz ama kimin ne zaman calacagini yonetir.

**Onemli kavramlar:**

```python
async def main():
```

`async` kelimesi "bu fonksiyon beklemeli islemler yapabilir" demektir.
Internet'ten veri cekmek veya dosya indirmek zaman alir. `async` sayesinde
program bu islemleri yaparken "donup kalmaz."

```python
asyncio.run(main())
```

Bu satir programi baslatir. `asyncio` Python'un "asenkron islemleri yonet"
kutuphanesidir.

**Is akisi (main.py icindeki adimlar):**

```
1. config.yaml dosyasini oku (ayarlar, API anahtarlari, kanallar)
2. Veritabanini baslat (hangi videolar daha once islendi?)
3. YouTube istemcisini baslat
4. AI ajanini baslat
5. Ses servisini baslat
6. Telegram bildiricisini baslat
7. Her kanal icin:
   a. Son videolari getir
   b. Her video icin:
      - Daha once islendi mi? Islenidyse atla.
      - Altyaziyi indir
      - AI ile analiz et
      - Veritabanina kaydet
8. Tum analizlerden gunluk rapor olustur
9. Raporu podcast'e cevir
10. Telegram'a gonder
```

---

### `src/youtube_client.py` - YouTube'dan Veri Cekici

Bu modul iki is yapar:
1. Bir kanalin son videolarini listeler
2. Bir videonun altyazisini indirir

**Video listeleme:**

```python
def get_latest_videos(self, channel_url, lookback_hours=24):
```

`yt-dlp` aracini kullanir. `yt-dlp`, YouTube'dan bilgi ceken bir aractir
(videoyu indirmez, sadece bilgiyi cevirir). `extract_flat=True` ayari
"sadece listeyi getir, videolarin icine girme" demektir.

**Altyazi indirme (3 yontemli):**

```python
def get_transcript(self, video_id):
```

Bu fonksiyon bir videonun konusma metnini elde etmeye calisir. Uc yontemi
sirayla dener:

1. **yt-dlp ile VTT indirme:** YouTube'dan `.vtt` formatinda altyazi
   dosyasi indirir. VTT dosyasi su sekilde gorunur:

   ```
   WEBVTT

   00:00:01.000 --> 00:00:05.000
   Merhaba arkadaslar, bugun onemli haberlerimiz var.

   00:00:05.000 --> 00:00:10.000
   Ilk haberimiz ekonomi ile ilgili.
   ```

   `_clean_vtt()` fonksiyonu zaman damgalarini ve gereksiz satirlari
   silerek sade metni cikarir.

2. **yt-dlp ile JSON3 indirme:** Bazi videolarda VTT yerine JSON3 formati
   gelir. `_clean_json3()` fonksiyonu bu formati parse eder.

3. **youtube_transcript_api:** Ilk iki yontem basarisiz olursa, farkli
   bir kutuphane ile denenir.

**Neden gecici dosyalar?**

`yt-dlp` altyaziyi bir dosyaya kaydeder (bellekte tutmaz). Bu yuzden:
- Gecici klasore (`tempfile.gettempdir()`) kaydet
- Oku
- Sil

`tempfile.gettempdir()` isletim sisteminin gecici dosya klasorunu verir
(Windows'ta genelde `C:\Users\...\AppData\Local\Temp`).

---

### `src/ai_agent.py` - Yapay Zeka Beyni

Bu modul Google Gemini API'yi kullanarak metin analizi yapar.

**Iki ana fonksiyon:**

1. `analyze_video()`: Tek bir videoyu analiz eder
2. `synthesize_daily_report()`: Tum analizleri birlestirip gun ozeti yazar

**Prompt nedir?**

AI'ya "ne yapmasi gerektigini" anlatan talimattir. `config.yaml` icindeki
`prompts` bolumunde tanimlidir. Ornegin:

```
"Sen uzman bir haber analistisin. Su videoyu analiz et..."
```

AI bu talimati alir ve JSON formatinda yapilandirilmis yanit dondurur:

```json
{
    "summary": "Video ozeti...",
    "key_claims": ["Iddia 1", "Iddia 2"],
    "importance_score": 85,
    "sentiment": "Negatif"
}
```

**Model fallback (yedekleme) sistemi:**

```python
FALLBACK_MODELS = [
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
    "gemini-2.0-flash",
    "gemini-2.0-flash-lite",
]
```

Google'in ucretsiz plani her model icin gunluk 20 istek siniri koyar.
Ancak her modelin **ayri** kotasi vardir. Program bir modelin kotasi
dolunca otomatik olarak sonraki modele gecer. Bu sayede toplam
4 x 20 = 80 istek/gun yapilabilir.

**Rate limiting nedir?**

API'ler cok hizli istek yapmanizi engeller. "Dakikada en fazla X istek"
gibi kurallar vardir. Programimiz:
- Her istek arasinda 2 saniye bekler
- 429 hatasi alirsa, API'nin soyledigi sureyi bekler
- Gunluk kota doluysa o modeli "tukenimis" listesine ekler

```python
if "429" in error_str or "RESOURCE_EXHAUSTED" in error_str:
    # Kota hatasi! Baska modele gec.
```

---

### `src/reporter.py` - Rapor Biclendirici

En basit modul. AI'nin urettigi analiz verilerini **Markdown** formatinda
bir rapor haline getirir.

**Markdown nedir?**

Duz metin ile zengin metin arasinda bir formattir:

```markdown
# Bu bir baslik
**Bu kalin yazi**
* Bu bir madde isareti
[Bu bir link](https://ornek.com)
```

Telegram bu formati destekler, bu yuzden rapor hem okunakli hem de
gorseli zengin olur.

**Onem sirasi:**

```python
sorted_videos = sorted(video_analyses,
    key=lambda x: x.get('analysis', {}).get('importance_score', 0),
    reverse=True)
```

Videolari AI'nin verdigi onem skoruna gore buyukten kucuge siralar.
En onemli haber en ustte gorulur.

---

### `src/audio_service.py` - Seslendirme Servisi

Metin-den-sese (Text-to-Speech / TTS) donusumu yapar. Microsoft Edge'in
TTS motorunu kullanir (ucretsiz, internete ihtiyac duyar).

```python
communicate = edge_tts.Communicate(text, self.voice)
await communicate.save(output_file)
```

Bu iki satir:
1. Metni seslendirme icin hazirla
2. MP3 dosyasi olarak kaydet

`await` kelimesi "bu islem zaman alir, bitene kadar bekle" demektir.

---

### `src/notifier.py` - Telegram Gondericisi

Olusturulan raporu ve podcast'i Telegram'a gonderir.

**Telegram API limitleri:**

Telegram bir mesajda en fazla 4096 karakter kabul eder. Rapor bundan
uzunsa, program metni 4000 karakterlik parcalara boler:

```python
if len(clean_text) > 4000:
    parts = [clean_text[i:i+4000] for i in range(0, len(clean_text), 4000)]
```

**Markdown temizleme:**

AI bazen hatali Markdown uretir (ornegin `*` isaretini acip kapatmaz).
Telegram bunu parse edemez ve hata verir. `_sanitize_markdown()` fonksiyonu
her satirdaki `*` ve `_` sayisinin cift olmasini saglar:

```python
star_count = line.count('*')
if star_count % 2 != 0:  # Tek sayi = kapanmamis
    idx = line.rfind('*')
    line = line[:idx] + line[idx+1:]  # Son * isaretini kaldir
```

Eger temizleme bile yetmezse, program "plain text" (duz metin) olarak gonderir.

---

### `src/database.py` - Hafiza (Veritabani)

SQLite veritabani kullanarak hangi videolarin daha once isledigini takip eder.
Bu sayede program her calistiginda ayni videoyu tekrar islemez.

**SQLAlchemy nedir?**

Python'dan veritabani islemleri yapmamizi kolaylastiran bir aractir.
SQL sorgusu yazmak yerine Python kodu yazariz:

```python
# SQL:  SELECT * FROM processed_videos WHERE id = '6XJwWf5UPng'
# Python (SQLAlchemy):
db_session.query(ProcessedVideo).filter_by(id='6XJwWf5UPng').first()
```

**Tablo yapisi:**

| Sutun | Tip | Aciklama |
|-------|-----|----------|
| `id` | String | YouTube video ID'si (benzersiz anahtar) |
| `title` | String | Video basligi |
| `channel` | String | Kanal adi |
| `processed_at` | DateTime | Islenme tarihi |

---

## Veri Akisi Diyagrami

```
config.yaml
    |
    v
main.py -----> YouTubeClient.get_latest_videos()
                    |
                    v
               [Video listesi]
                    |
                    v
               YouTubeClient.get_transcript()
                    |
                    v
               [Altyazi metni]
                    |
                    v
               GeminiAgent.analyze_video()
                    |
                    v
               [Analiz JSON: ozet, skor, iddialar]
                    |
                    v
               GeminiAgent.synthesize_daily_report()
                    |
                    v
               [Gun ozeti + podcast scripti]
                   / \
                  /   \
                 v     v
     Reporter          AudioService
   (Markdown)        (MP3 podcast)
                 \   /
                  \ /
                   v
            TelegramNotifier
             (Mesaj + Ses)
                   |
                   v
              Telegram Bot
            (kullaniciya ulasir)
```

---

## Anahtar Kavramlar Sozlugu

| Kavram | Aciklama |
|--------|----------|
| **API** | Application Programming Interface. Iki yazilimin birbiriyle konusmasi icin kullanilan "anlasilmis dil." Gemini API'yi cagirdiginizda aslinda Google'in sunucusuna bir HTTP istegi gonderiyorsunuz. |
| **API Key** | API'yi kullanma izninizi kanitlayan sifre. Kimseyle paylasilmamali. |
| **async/await** | Python'da "beklemeli islemleri" yonetme yontemi. `await` "bu is bitene kadar bekle ama bu arada baska isler yapilabilir" demektir. |
| **JSON** | JavaScript Object Notation. Yapilandirilmis veri formatidir. `{"isim": "Ali", "yas": 25}` gibi. AI'nin yanitlari JSON olarak gelir. |
| **Markdown** | Duz metin ile zengin metin arasinda basit bir bicimlendirme dili. `**kalin**`, `*italik*`, `# baslik` gibi. |
| **Rate Limit** | Bir API'nin belirli zaman diliminde kabul edecegi maksimum istek sayisi. Asilirsa 429 hatasi doner. |
| **SQLite** | Dosya tabanli, hafif bir veritabani. Sunucu gerektirmez. Tek bir `.db` dosyasindan olusur. |
| **TTS** | Text-to-Speech. Metni konusmaya ceviren teknoloji. |
| **VTT** | WebVTT. YouTube altyazilarinin dosya formatidir. Zaman damgalari ve metin icerir. |
| **YAML** | Insanin okuyabilecegi bir yapilandirma dosyasi formati. `config.yaml` bu formattadir. |
| **yt-dlp** | YouTube'dan bilgi ve icerik ceken acik kaynakli arac. Bu projede sadece altyazi ve video bilgisi icin kullanilir. |

---

## Kodu Degistirmek Isteyenler Icin Ipuclari

### Yeni bir kanal eklemek

`config.yaml` dosyasindaki `channels` listesine ekleyin. Kod degisikligi gerekmez.

### Farkli bir AI modeli denemek

`config.yaml` icindeki `model_name` degerini degistirin. Mevcut secenekler
icin Google AI Studio'yu kontrol edin.

### Farkli bir dilde analiz yapmak

`config.yaml` icindeki `prompts` bolumundeki metinleri istediginiz dile cevirebilirsiniz.
Ayrica `tts_voice` degerini de o dile uygun bir ses ile degistirin.

### Telegram yerine baska bir yere gondermek

`src/notifier.py` dosyasini degistirin veya yeni bir bildirim modulu yazin.
`main.py` icinde `notifier.send_report()` cagrisi yerine kendi fonksiyonunuzu cagirin.

### Rapor formatini degistirmek

`src/reporter.py` dosyasindaki `create_markdown_report()` fonksiyonunu
duzenleyin. Markdown formatini istediginiz gibi degistirebilirsiniz.

---

## Hata Ayiklama (Debug)

### Log dosyasini okumak

`agent.log` dosyasi programin her adimini kaydeder. Hata olustugunda
bu dosyayi acin ve `ERROR` kelimesini arayin:

```bash
# Son 50 satiri goster
# Windows (PowerShell)
Get-Content agent.log -Tail 50

# Mac / Linux
tail -50 agent.log
```

### Log seviyesini artirmak

`config.yaml` icinde `log_level` degerini `DEBUG` yapin. Bu, programin
her adimininda cok daha fazla detay yazmasini saglar.

### Veritabanini sifirlamak

Programin tum videolari yeniden islemesini istiyorsaniz:

```bash
# Windows
del agent_memory.db

# Mac / Linux
rm agent_memory.db
```

---

## Batch Dosyalari (Windows Otomasyon)

Projenin Windows entegrasyonu 4 batch dosyasi ile saglanir. Tum `.bat` dosyalari
**CRLF** satir sonlari ve **ASCII** encoding ile yazilmalidir. LF-only dosyalar
Windows CMD'de calismaz.

### `install.bat` - Ilk Kurulum

Bir kere calistirilir. Sirayla su islemleri yapar:

1. Python'un yolda (PATH) olup olmadigini kontrol eder
2. Python versiyonunun 3.10+ oldugundan emin olur
3. Eski `venv/` varsa siler, yenisini olusturur
4. `pip install -r requirements.txt` ile paketleri yukler
5. `config.example.yaml`'i `config.yaml`'a kopyalar (yoksa)

**Neden `>nul 2>&1`?** Bazi komutlarin ciktisi (ornegin `pip upgrade`)
kullaniciyi gereksiz metin ile biktirmamak icin gizlenir.

### `run_daily.bat` - Calistirici

Her calistirmada su kontrolleri yapar:

1. `venv\Scripts\activate.bat` var mi? (yoksa → hata)
2. `venv\pyvenv.cfg` icindeki `home` yolu gecerli mi?
   - Baska bir makineden kopyalanan venv'de `home = C:\Users\Ali\...` yazar
     ama yeni makinede bu yol yoktur → venv'i otomatik yeniden olusturur
3. `config.yaml` var mi? (yoksa → hata)
4. `main.py`'yi calistirir

**`pause` yok (bilerek):** Bu script Task Scheduler tarafindan cagrilabilir.
`pause` olursa scheduler gorevi sonsuza kadar bekler.

### `package.bat` - Dagitim Paketi

`youtubeNewsAgent_DIST/` klasoru olusturur. Icerige dahil edilenler:

- Tum `.py` kaynak dosyalari
- `.bat` scriptler
- `requirements.txt`, `config.example.yaml`
- Dokumanlar (`README.md`, `DEVELOPER_GUIDE.md`)

Dahil **edilmeyenler**: `venv/`, `config.yaml`, `agent_memory.db`,
`agent.log`, `daily_podcast.mp3`, `__pycache__/`

Bu klasor USB ile baska bir bilgisayara kopyalanabilir.

### `setup_scheduler.bat` - Zamanlanmis Gorev

Windows Task Scheduler'a gunluk gorev kaydeder:

1. Admin yetkisi kontrol eder (`net session`)
2. venv ve config varligi kontrol eder
3. Kullanicidan saat sorar (varsayilan: 7), sayi dogrulamasi yapar
4. `schtasks /create` ile gorev olusturur
   - `/ru %USERDOMAIN%\%USERNAME%` → mevcut kullanici hesabi ile calisir
     (per-user Python kurulumlarinda da calismasi icin SYSTEM yerine)
   - `/rl HIGHEST` → yuksek ayricalik

**`/ru SYSTEM` neden kullanilmiyor?** Python per-user kurulumlarda
`C:\Users\Ali\AppData\Local\Programs\Python` yolundadir. SYSTEM hesabi
bu yola erisemez. Mevcut kullanici ile calistirmak daha guvenilirdir.

---

## Kullanilan Kutuphaneler

| Kutuphane | Ne Icin Kullaniliyor |
|-----------|---------------------|
| `google-genai` | Google Gemini AI API ile iletisim |
| `yt-dlp` | YouTube'dan video listesi ve altyazi cekme |
| `youtube-transcript-api` | Yedek altyazi cekme yontemi |
| `edge-tts` | Microsoft Edge TTS ile metin-sese donusum |
| `python-telegram-bot` | Telegram Bot API ile mesaj gonderme |
| `sqlalchemy` | SQLite veritabani yonetimi |
| `pyyaml` | YAML dosyalarini okuma |
