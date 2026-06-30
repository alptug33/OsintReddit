# Proje Çalıştırma Kılavuzu

Bu proje, Reddit üzerinden Açık Kaynak İstihbaratı (OSINT) toplamak, şüpheli siber güvenlik varlıklarını (e-posta, IP, telefon, kripto cüzdanı) çıkarmak ve hedef profillerin aktivite zaman haritalarını oluşturmak amacıyla geliştirilmiş FastAPI backend ve modern bir HTML/JS frontend arayüzüne sahip tam donanımlı bir uygulamadır.

Projeyi iki farklı yöntemle çalıştırabilirsiniz: **Yerel Python Ortamı** veya **Docker**.

---

## Yöntem 1: Yerel Python Ortamı ile Çalıştırma

Bilgisayarınızda Python 3.10 veya üzeri bir sürümün kurulu olduğundan emin olun.

### 1. Dizin İçerisine Girin
Powershell veya Terminal ekranını açarak projenin bulunduğu klasöre gidin:
```bash
cd c:\Users\alptu\Desktop\stajdefteri\reddit_osint_scraper
```

### 2. Gerekli Kütüphaneleri Yükleyin
Proje bağımlılıklarını kurmak için aşağıdaki komutu çalıştırın (kütüphaneler bilgisayarınızda zaten yüklü durumdadır):
```bash
pip install -r requirements.txt
```

### 3. Uygulamayı Başlatın
Uvicorn sunucusunu başlatarak web uygulamasını ayağa kaldırın:
```bash
python -m uvicorn app.main:app --reload
```
Sunucu başarıyla başladıktan sonra terminalde şu satırı göreceksiniz:
`INFO: Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)`

### 4. Arayüze Erişin
Tarayıcınızı açın ve şu adrese gidin:
👉 [http://127.0.0.1:8000](http://127.0.0.1:8000)

---

## Yöntem 2: Docker ile Çalıştırma (Konteynerizasyon)

Eğer bilgisayarınızda Docker ve Docker Compose kuruluysa, hiçbir kütüphane kurmadan tek bir komutla uygulamayı çalıştırabilirsiniz.

### 1. Docker İmajını Derleyin ve Çalıştırın
Proje klasörünün altındayken terminale şu komutu yazın:
```bash
docker-compose up --build
```
Bu komut gerekli Docker imajını oluşturacak, SQLite veri tabanını mount edecek ve sunucuyu 8000 portunda başlatacaktır.

### 2. Arayüze Erişin
👉 [http://127.0.0.1:8000](http://127.0.0.1:8000)

---

## 💡 Reddit API Bağlantısını Yapılandırma (Opsiyonel)

Uygulama, varsayılan olarak **Mock Veri Modu** ile başlar. Reddit API anahtarınız olmasa bile veri tabanına yapay ama son derece gerçekçi siber tehdit ve kullanıcı verileri ekleyip grafikleri çizebilirsiniz. 

Eğer gerçek Reddit verilerini kazımak isterseniz:
1. [Reddit Preferences App](https://www.reddit.com/prefs/apps) adresine gidin.
2. Sayfanın en altındaki **"are you a developer? create another app..."** butonuna tıklayın.
3. Uygulama tipini **script** olarak seçin, isim verin ve `redirect uri` kısmına `http://localhost:8000` yazıp kaydedin.
4. Oluşan **Client ID** (uygulama isminin hemen altındaki karakter grubu) ve **Client Secret** kodlarını alın.
5. Windows ortam değişkenlerine (Environment Variables) ekleyin veya Docker kullanıyorsanız `docker-compose.yml` dosyasındaki şu alanları doldurun:
   - `REDDIT_CLIENT_ID`
   - `REDDIT_CLIENT_SECRET`
   - `REDDIT_USER_AGENT`

---

## Birim Testleri Çalıştırma

Regex algoritmalarının, duygu durumu analiz kütüphanesinin ve mock kazıyıcının doğruluğunu test etmek için:
```bash
python -m pytest
```
Komut sonrasında testlerin başarıyla geçtiğini (`3 passed`) görebilirsiniz.
