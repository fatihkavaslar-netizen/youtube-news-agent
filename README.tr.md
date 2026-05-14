# YouTube Haber Ajani

> **Dil / Language:** [English](README.md) | **Türkçe**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![Status: Kisisel Proje](https://img.shields.io/badge/durum-kisisel--proje-lightgrey)](SUPPORT.md)
[![Bakim: Best-effort](https://img.shields.io/badge/bakim-best--effort-orange)](SUPPORT.md)
[![CI](https://github.com/fatihkavaslar-netizen/youtube-news-agent/actions/workflows/ci.yml/badge.svg)](https://github.com/fatihkavaslar-netizen/youtube-news-agent/actions/workflows/ci.yml)

> ### Kisisel, egitim amacli kullanim icin
>
> Bu **kisisel bir hobi projesidir**, tek kisi tarafindan **best-effort** (zaman olunca) bakiliyor. **YouTube, Google, Telegram veya Microsoft ile iliskili degildir** (bkz. [NOTICE](NOTICE)). MIT Lisansi ile **hicbir garanti verilmeden** dagitilir. Issue acmadan once lutfen [SUPPORT.md](SUPPORT.md)'yi okuyun — beklentileri (yanit suresi, kapsam) durustce listeler.

YouTube kanallarini otomatik takip eden, videolari yapay zeka ile analiz edip ozetleyen ve sonuclari Telegram'a gonderen bir aractir.

## Ne Yapar?

1. Belirlediginiz YouTube kanallarinin son videolarini bulur
2. Videolarin altyazilarini indirir
3. Google Gemini AI ile her videoyu analiz eder (ozet, onem skoru, iddialar)
4. Tum analizlerden bir "Gunun Ozeti" raporu olusturur
5. Raporu sesli podcast'e cevirir (Turkce)
6. Her seyi Telegram'a gonderir

---

## Gereksinimler

- **Python 3.10+** (https://python.org adresinden indirin, kurulumda "Add Python to PATH" isaretleyin)
- **Google Gemini API anahtari** (ucretsiz)
- **Telegram bot** (ucretsiz)
- **Internet baglantisi**

---

## Kurulum (Adim Adim)

### 1. Projeyi kopyalayin

Proje klasorunu bilgisayariniza kopyalayin. Ornegin: `C:\Projeler\youtubeNewsAgent`

### 2. install.bat calistirin

Proje klasorunde `install.bat` dosyasina cift tiklayin.

Bu script otomatik olarak:
- Python versiyonunuzu kontrol eder
- Sanal ortam (venv) olusturur
- Gerekli tum paketleri yukler
- `config.yaml` dosyasini ornekten olusturur

### 3. API anahtarlarini alin

#### Google Gemini (Yapay Zeka)

1. https://aistudio.google.com/apikey adresine gidin
2. Google hesabinizla giris yapin
3. "Create API Key" butonuna tiklayin
4. Anahtari kopyalayin (ornek: `AIzaSyB...`)

#### Telegram Bot

1. Telegram'da [@BotFather](https://t.me/BotFather) ile konusma baslayin
2. `/newbot` yazin
3. Bot icin bir isim verin (ornek: "Benim Haber Botum")
4. Bot icin bir kullanici adi verin (ornek: `benim_haber_botu_bot`)
5. BotFather size bir **token** verecek (ornek: `7956738479:AAEUq...`). Bunu kopyalayin.

#### Telegram Chat ID

1. Telegram'da [@userinfobot](https://t.me/userinfobot) ile konusma baslayin
2. `/start` yazin
3. Bot size **Id** numaranizi gosterecek (ornek: `2025634812`). Bunu kopyalayin.

> **Not:** Botu olusturdugunuzda, Telegram'da botunuzu bulup `/start` yazin.
> Aksi halde bot size mesaj gonderemez.

### 4. config.yaml dosyasini doldurun

`config.yaml` dosyasini bir metin duzenleyici ile acin ve API anahtarlarinizi girin:

```yaml
api_keys:
  gemini: "AIzaSyB...buraya_kendi_anahtarinizi_yazin..."
  telegram_bot_token: "7956738479:AAEUq...buraya_bot_tokeninizi_yazin..."
  telegram_chat_id: "2025634812"
```

#### Alternatif: Ortam degiskeni ile (CI / sunucu kullanimi)

API anahtarlarini `config.yaml`'a yazmak yerine ortam degiskenlerinden okuyabilirsiniz.
Tanimliysa **ortam degiskeni** her zaman config.yaml'in onunde gelir.

| Ortam degiskeni | Karsilik geldigi config alani |
|-----------------|-------------------------------|
| `GEMINI_API_KEY` | `api_keys.gemini` |
| `TELEGRAM_BOT_TOKEN` | `api_keys.telegram_bot_token` |
| `TELEGRAM_CHAT_ID` | `api_keys.telegram_chat_id` |

PowerShell ornegi:

```powershell
$env:GEMINI_API_KEY = "AIzaSy..."
$env:TELEGRAM_BOT_TOKEN = "1234:ABC..."
$env:TELEGRAM_CHAT_ID = "123456789"
.\run_daily.bat
```

### 5. Takip edilecek kanallari ekleyin

Ayni `config.yaml` dosyasinin `channels` bolumune kanallarini ekleyin:

```yaml
channels:
  - name: "CNN Turk"
    url: "https://www.youtube.com/@cnnturk/videos"
  - name: "Ornek Kanal"
    url: "https://www.youtube.com/@KanalAdi/videos"
```

> **URL nasil bulunur?**
> YouTube'da kanala gidin, "Videolar" sekmesine tiklayin, tarayicidaki URL'yi kopyalayin.

---

## Cikti Dilini Ozellestirme

Varsayilan ayar **Turkce** icin ayarlanmistir (analiz prompt'lari ve TTS sesi). Ingilizce cikti uretmek icin:

```yaml
settings:
  language: en
  tts_voice: en-US-GuyNeural   # erkek ses (kadin icin: en-US-JennyNeural)
```

Diger desteklenen diller ayni `<dil>` / `<ses>` deseniyle (`de`, `fr`, `es`, `ar`, vb.). Microsoft Edge TTS 70+ yerel ayar icin ses sunuyor — [tam liste icin tiklayin](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/language-support#prebuilt-neural-voices).

| Ses | Dil | Cinsiyet |
|---|---|---|
| `en-US-GuyNeural` | Ingilizce (ABD) | Erkek |
| `en-US-JennyNeural` | Ingilizce (ABD) | Kadin |
| `en-GB-RyanNeural` | Ingilizce (UK) | Erkek |
| `en-GB-SoniaNeural` | Ingilizce (UK) | Kadin |
| `de-DE-ConradNeural` | Almanca | Erkek |
| `fr-FR-HenriNeural` | Fransizca | Erkek |
| `tr-TR-AhmetNeural` | Turkce | Erkek |
| `tr-TR-EmelNeural` | Turkce | Kadin |

---

## Kullanim

### Ortam dogrulamasi (calistirmadan once)

Hicbir gercek is yapmadan config + bagimlilik + DB yazilabilirligini kontrol etmek icin:

```powershell
.\venv\Scripts\python.exe main.py --check
```

Surum bilgisi:

```powershell
.\venv\Scripts\python.exe main.py --version
```

### Manuel calistirma (test)

`run_daily.bat` dosyasina cift tiklayin. Program sirasiyla:

1. Kanallari tarar (her kanal ~10 saniye)
2. Altyazilari indirir (her video ~3 saniye)
3. AI analiz yapar (her video ~10 saniye)
4. Rapor olusturur
5. Podcast seslendirir (~15 saniye)
6. Telegram'a gonderir

**Toplam sure:** Yaklasik 3-5 dakika (9 video icin).

#### Telegram cikti ornegi

Telegram mesaji bir Markdown bulteni gibi gorunur: tek satirlik "Gunluk Ozet" baslik, gunun videolarini birlestiren bir sentez paragrafi, ve her video icin onem skoru + ana iddialarla bolumler.

```markdown
# Gunluk Ozet - 2026-05-14

Bugunkun dokuz videosu uc tema etrafinda toplaniyor: makroekonomik
goruntu (Fed tutanaklari, EUR/USD), AI politikalari (EU AI Yasa
yururluk takvimi) ve dongusel ekonomi uzerine uzun bir roportaj.

---

## CNN Turk - "Fed tutanaklarinin icinde" (onem: 8/10)

Ana iddialar:
- Iki uye Q3'te 25 bp indirim ihtimaline isaret etti.
- Ucret artisi projeksiyonlari %3.4'e cekildi.
- ...
```

Yanindaki MP3 podcast, `tts_voice` ile yapilandirilan dilde Edge TTS tarafindan uretilir ve ayri bir Telegram ses eki olarak gelir.

### Otomatik gunluk calistirma

`setup_scheduler.bat` dosyasini **yonetici olarak** calistirin:

- Kacta calismasini istediginizi sorar (ornek: `7` → 07:00)
- Windows Gorev Zamanlayici'ya otomatik olarak kaydeder
- Bilgisayar acik oldugu surece, oturum kapali olsa bile calisir

Gorevi iptal etmek icin:
```
schtasks /delete /tn "YouTubeHaberAjani" /f
```

---

## Ayarlar Rehberi

`config.yaml` dosyasindaki tum ayarlar:

| Ayar | Varsayilan | Aciklama |
|------|-----------|----------|
| `model_name` | `gemini-2.5-flash` | Kullanilacak AI modeli |
| `language` | `tr` | Analiz dili |
| `tts_voice` | `tr-TR-AhmetNeural` | Podcast sesi |
| `lookback_hours` | `168` | Son kac saatin videolarina bakilsin (168 = 1 hafta) |
| `max_videos_per_channel` | `3` | Kanal basina islenecek video sayisi |
| `log_level` | `INFO` | Log detay seviyesi |
| `db_path` | `agent_memory.db` | SQLite veritabani yolu |
| `podcast_path` | `output/daily_podcast.mp3` | Uretilen MP3 yolu |

### AI Model Secenekleri

| Model | Hiz | Ucretsiz Limit |
|-------|-----|----------------|
| `gemini-2.5-flash` | Hizli | 20 istek/gun |
| `gemini-2.5-flash-lite` | Cok hizli | 20 istek/gun |
| `gemini-2.0-flash` | Hizli | 20 istek/gun |

> Program bir modelin ucretsiz kotasi dolunca otomatik olarak diger modele gecer.
> 3 kanal x 3 video = 9 analiz + 1 sentez = 10 istek, tek model ile rahatca yetisir.

### TTS Ses Secenekleri

| Ses | Dil | Cinsiyet |
|-----|-----|----------|
| `tr-TR-AhmetNeural` | Turkce | Erkek |
| `tr-TR-EmelNeural` | Turkce | Kadin |
| `en-US-GuyNeural` | Ingilizce | Erkek |
| `en-US-JennyNeural` | Ingilizce | Kadin |

---

## Sik Sorulan Sorular

### "Transkript yok, atlaniyor" uyarisi aliyorum

Bazi videolarin altyazisi yoktur (ornegin canli yayinlar veya kisa videolar). Bu normaldir, program bu videolari atlayarak devam eder.

### "RESOURCE_EXHAUSTED" hatasi aliyorum

Gunluk ucretsiz API kotaniz dolmus. Cozumler:
- Yarin tekrar calistirin (kota her gun sifirlanir)
- `max_videos_per_channel` sayisini azaltin

### Program ikinci kez calistiginda "Video zaten islenmis" diyor

Bu normaldir. Program ayni videoyu iki kez islememek icin veritabaninda kayit tutar. Sifirdan baslamak isterseniz `agent_memory.db` dosyasini silin.

### Telegram'a mesaj gelmiyor

1. Telegram'da botunuza `/start` yazdiginizdan emin olun
2. `config.yaml` icindeki `telegram_chat_id` ve `telegram_bot_token` degerlerini kontrol edin

### "[SSL: CERTIFICATE_VERIFY_FAILED]" hatasi aliyorum

Kurumsal ag/proxy/firewall ortamlarinda Python varsayilan sertifika havuzu Windows
sertifikalarini gormez. `install.bat` artik `pip-system-certs` paketini otomatik
yukler — bu paket Windows sertifika deposunu requests/urllib3'e enjekte eder.

Manuel duzeltme:

```powershell
.\venv\Scripts\python.exe -m pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org pip-system-certs
```

### "agent_memory.db" yedek / sifirlama

| Islem | Komut |
|-------|-------|
| Yedek al | `copy agent_memory.db agent_memory_backup.db` |
| Yedekten geri yukle | `copy agent_memory_backup.db agent_memory.db /y` |
| Sifirdan basla (tum kayitli videolar silinir) | `del agent_memory.db` |

> Sifirlama sonrasi eski videolar tekrar islenir ve Telegram'a gonderilir. Eger
> bunu istemiyorsaniz `lookback_hours` degerini dusurun.

---

## Dosya Yapisi

```
youtubeNewsAgent/
|-- main.py                  # Ana program
|-- config.yaml              # Sizin ayarlariniz (API anahtarlari, kanallar)
|-- config.example.yaml      # Ornek ayar dosyasi
|-- requirements.txt         # Python paket listesi
|-- install.bat              # Ilk kurulum (bir kere calistirin)
|-- run_daily.bat            # Manuel calistirma / test
|-- setup_scheduler.bat      # Otomatik gunluk calistirma kurulumu
|-- package.bat              # Dagitim paketi olusturucu
|-- README.md                # Bu kilavuz
|-- DEVELOPER_GUIDE.md       # Gelistirici kilavuzu
|-- .gitignore               # Git disinda tutulacak dosyalar
+-- src/                     # Kaynak kod modulleri
    |-- __init__.py          # Python paket isaretleyici
    |-- ai_agent.py          # Google Gemini AI baglantisi
    |-- youtube_client.py    # YouTube video ve altyazi indirici
    |-- notifier.py          # Telegram bildirim gondericisi
    |-- reporter.py          # Rapor biclendirici
    |-- audio_service.py     # Metinden sese donusturucu
    +-- database.py          # Islenmis video veritabani
```

### Calisma zamani olusturulan dosyalar

| Dosya | Aciklama | Silinebilir mi? |
|-------|----------|----------------|
| `agent_memory.db` | Islenmis video veritabani | Evet (sifirdan baslar) |
| `agent.log` | Calisma kayitlari | Evet |
| `output/daily_podcast.mp3` | Son uretilen podcast | Evet |

---

## Gelistirici Notlari

### Test calistirma

```powershell
.\venv\Scripts\activate
pip install -r dev-requirements.txt
pytest tests/ -v
pytest tests/ --cov=src --cov-report=term-missing
```

### Guvenlik (CVE) taramasi

Yeni surum ciktarmadan once bagimlilik agindaki bilinen aciklari tarayin:

```powershell
pip-audit -r requirements.txt
```

CRITICAL/HIGH bulgular: ya paketi guncelleyin ya da gerekceli pin override yapin.

---

## Baska Bir Bilgisayara Tasima

`package.bat` dosyasini calistirin. Bu script:
- venv, log, db ve mp3 olmadan temiz bir `youtubeNewsAgent_DIST/` klasoru olusturur
- USB ile hedef bilgisayara kopyalanmaya hazir

Hedef bilgisayarda sirasiyla:
1. `install.bat` calistirin
2. `config.yaml` dosyasini doldurun
3. `run_daily.bat` ile test edin
4. `setup_scheduler.bat` ile otomatik zamanlama kurun

---

## Proje Durumu ve Destek

Bu, tek kisi tarafindan best-effort (zaman olunca) bakilan **kisisel bir hobi projesidir**. Issue acmadan once [SUPPORT.md](SUPPORT.md) dosyasini okuyun — beklentileri durustce listeler.

| | |
|---|---|
| **Bakim seviyesi** | Best-effort, duzensiz. Bazen haftalarca aktif, bazen aylarca sessiz. |
| **Yanit suresi** | Genelde 1-4 hafta. Bazen daha uzun. Bazen hic — kisisel almayin. |
| **En hizli cozum yolu** | Reproducer testi + fix iceren bir Pull Request acin. PR'lar her zaman issue'lardan once incelenir. |
| **Kapsam disi olanlar** | Anti-detection / rate-limit asma, scaled scraping, multi-account akislari, ticari entegrasyonlar. Bkz. [SUPPORT.md](SUPPORT.md). |
| **Fork etme** | Tesvik edilir. MIT lisansi izinsiz fork'a izin verir. Bakim biterse cekinmeden fork'layin. |

---

## Katki Saglama

Katki, hata raporu ve ozellik onerileri kabul edilir ama **kapsam bilincli olarak dardir**. Lutfen:

1. Once [SUPPORT.md](SUPPORT.md)'yi okuyun — kapsam disi olanlar listelenir.
2. Gelistirme akisi icin [CONTRIBUTING.md](CONTRIBUTING.md) okuyun.
3. [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) okuyun — Contributor Covenant 2.1 uygulanir.
4. [Issue template'lerini](.github/ISSUE_TEMPLATE) kullanin — minimum reproduksiyon adimi olmayan issue'lar yorum yapilmadan kapatilabilir.
5. Mumkunse issue yerine Pull Request acin — PR'lar daha hizli incelenir.
6. Guvenlik konularinda [SECURITY.md](SECURITY.md)'yi izleyin — public issue **acmayin**.

---

## Sorumluluk Reddi

Bu yazilim **OLDUGU GIBI** ([MIT License](LICENSE) kapsaminda) ve hicbir garanti olmaksizin saglanir. Iliski/marka/kullanim niyeti hakkinda tam beyan icin [NOTICE](NOTICE) dosyasina bakin.

- **Kisisel, egitim amacli kullanim**: Bu arac yalnizca kisisel, ticari olmayan, egitim ve arastirma amacli kullanim icin tasarlanmistir. Ticari dagitim, mass scraping, icerik yeniden dagitimi veya herhangi bir ucuncu taraf hizmetini olcek olarak etkileyecek calismalar icin **degildir**. Bu yazilimi kullanarak, ucuncu taraf platformlarin Hizmet Kosullarina uyumun **sizin sorumlulugunuzda** oldugunu kabul edersiniz.
- **YouTube icerigi**: Bu arac, bagimsiz acik kaynak projeler olan [`yt-dlp`](https://github.com/yt-dlp/yt-dlp) ve [`youtube-transcript-api`](https://github.com/jdepoix/youtube-transcript-api) ile public video meta verisi ve altyazi ceker. Bu proje **YouTube veya Google LLC ile iliskili, onlar tarafindan onaylanmis veya sponsorlanmis degildir**. "YouTube" Google LLC'nin tescilli markasidir.
- **AI uretimi ozetler**: Ozetler ve raporlar bir Buyuk Dil Modeli tarafindan uretilir; tutarsizlik, halusinasyon veya onyargi icerebilir. **Onemli kararlarda her zaman orijinal kaynaktan dogrulayin.**
- **Ucuncu taraf servisleri**: Bu proje Google Gemini, Telegram ve Microsoft Edge TTS'e bagimlidir. Servis kullanilabilirligi, kotalar ve kosullar bu saglayicilara aittir. Yazar bu saglayicilarin **hicbiriyle bagli degildir**.
- **Sorumluluk yok**: Yazar ve katkida bulunanlar bu yazilimin kullanimindan dogan dogrudan ya da dolayli zararlardan (veri kaybi, servis askiya alimi, hesap kapatilmasi veya ucuncu taraf saglayicilarla sozlesmesel uyusmazliklar dahil) sorumlu degildir.
- **Garanti yok**: SLA yok, destek yukumlulugu yok. Gercekci beklentiler icin [SUPPORT.md](SUPPORT.md)'ye bakin.

---

## Yazarin Notu

Kodlamaya 1990'larda ITU Elektronik Muhendisligi ogrencisi olarak basladim; o donemde "Numerical Recipes in C" kitabini neredeyse hatmetmistim ve C'de yazdigim simulasyon odevlerimin disketleri elden ele dolasirdi. 1995'te, Chua devrelerinin 2 boyutlu bir dizisinin yapay sinir agi olarak sayisal analizi konulu bir IEEE makalesine katki sunmak icin once C++ dilinde bir simulator yazdim ([makale][chua-1995]). Maalesef o donemde GitHub yoktu; bu yuzden hicbir ogrenci projem acik kaynak olarak yayinlanmadi. Belki bazi projelerimi yavas yavas ilerideki gunlerde yayinlarim. Sonraki profesyonel kariyerimde Siemens, Inform, Mavisis ve Storemate gibi firmalarda, UPS, solar inverter, PCS ve BMS gibi guc elektronigi urunleri icin gercek zamanli MCU'larda kosan bare-metal C ve assembler dijital kontrol kodlari yazdim. Maalesef gizlilik nedeniyle bu kodlarin hicbirisi acik kaynakli olamadi.

Son birkac yildir, MCU kod gelistirme calismalarinin yaninda, vibe coding ile firmadaki islerimi kolaylastiran ajanlar yapmaya basladim. Bunlar da hem gizlilik hem de sirket disindakilerin isine yaramayacagi icin acik kaynakli olamadi.

Yogun programim, YouTube'da saatlerce haber videosu izlememe pek izin vermediginden, en sevdigim haber kanallarindaki videolari ozetleyen ve telefonuma Telegram uzerinden gonderen bir ajani vibe-coded olarak yazdim. Adini "youtube-news-agent" koydum. Bir iki yildir kullaniyorum; arabayla giderken sectigim haberleri yaklasik on bes dakikada dinleyebiliyorum. Bu, GitHub'da acik olarak paylasma firsati buldugum ilk projem oluyor. Buyuk bir iddiam yok; sadece vibe coding ile kendim icin yararli bir sey yapmak istedim ve sonucu sizinle paylasmak istedim. Boylece 58 yasinda nihayet ilk acik kaynak kodumu GitHub'da yayinlamak kismet oldu. Umarim sizin icin de yararli olur.

> Yazarin orijinal Ingilizce metni: [README.md](README.md#a-note-from-the-maintainer).

[chua-1995]: https://people.eecs.berkeley.edu/~chua/papers/Kavaslar95.pdf

---

## Lisans

[MIT](LICENSE) (c) 2026 Fatih KAVASLAR
