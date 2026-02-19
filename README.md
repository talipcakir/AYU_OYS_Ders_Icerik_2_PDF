# OYS Ders PDF Exporter

Ahmet Yesevi Üniversitesi OYS (Öğrenci Yönetim Sistemi) üzerindeki ders içeriklerini PDF olarak dışa aktaran araç.

## Özellikler

- Ders içerik listesindeki tüm sayfaları otomatik olarak PDF'e çevirir
- Değerlendirme sorularını (quiz) otomatik olarak tespit eder ve PDF'e ekler
- Soruların doğru cevaplarını işaretli olarak gösterir
- Başlıkları otomatik numaralandırır
- Arka planda çalışarak toplu PDF oluşturur

## Kurulum

```bash
# Sanal ortam oluştur
python -m venv .venv

# Sanal ortamı aktif et (Windows)
.venv\Scripts\activate

# Bağımlılıkları yükle
pip install -r requirements.txt
```

## Kullanım

```bash
python main.py
```

### Adımlar

1. Script çalıştırıldığında Chrome tarayıcı açılır
2. OYS sitesine giriş yapın
3. PDF almak istediğiniz dersin içerik sayfasına gidin (sol tarafta ders başlıklarının listelendiği sayfa)
4. Sağ üstteki mavi **"PDF'e Çevir"** butonuna tıklayın
5. Tarayıcı arka plana alınır ve PDF'ler otomatik oluşturulur
6. PDF'ler `pdf_output` klasörüne kaydedilir

## Çıktı Formatı

### PDF Dosyaları
- Her ders içeriği ayrı bir PDF olarak kaydedilir
- Dosya adları numara ve başlık içerir (örn: `1.1 Bilgisayar Programlamanın Tarihçesi.pdf`)

### Quiz/Değerlendirme Soruları
Değerlendirme sayfalarında quiz soruları otomatik olarak PDF'e eklenir:

```
Soru 1: Elektrik sinyali bir kablodan geçerken...

○ A) Laser
○ B) Mikrodalga
✓ C) Elektromanyetik  (doğru cevap - yeşil)
○ D) Statik elektrik

Doğru Cevap: C
```

## Başlık Numaralandırma Kuralları

- Numarasız başlıklar "0" ile numaralandırılır
- "Bölüm " metni otomatik silinir
- Alt başlıklar ana numaraya göre sıralanır

## Gereksinimler

- Python 3.8+
- Google Chrome tarayıcı
- İnternet bağlantısı

## Bağımlılıklar

- selenium
- webdriver-manager
- requests

## Lisans

MIT
