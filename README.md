# OYS Ders PDF Exporter

Ahmet Yesevi Üniversitesi OYS (Öğrenci Yönetim Sistemi) üzerindeki ders içeriklerini PDF olarak dışa aktaran araç.

## Özellikler

- Ders içerik listesindeki tüm sayfaları otomatik olarak PDF'e çevirir
- Değerlendirme sorularını (quiz) otomatik olarak tespit eder ve PDF'e ekler
- Soruların doğru cevaplarını işaretli olarak gösterir
- Başlıkları otomatik numaralandırır
- Arka planda çalışarak toplu PDF oluşturur
- Tüm PDF'leri tek bir dosyada birleştirebilir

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

### PDF Dışa Aktarma

```bash
python main.py
```

### PDF Birleştirme

Tüm PDF'leri tek bir dosyada birleştirmek için:

```bash
python merge.py
```

Bu komut `pdf_output` klasöründeki tüm PDF'leri `000_Birlestirilmis_Ders_Icerigi.pdf` adıyla birleştirir.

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
- pypdf

## Sorumluluk Reddi

Bu araç yalnızca kişisel kullanım ve eğitim amaçlı geliştirilmiştir. Bu script kullanılarak erişilen, indirilen veya PDF'e dönüştürülen içerikler telif hakkı, fikri mülkiyet veya diğer yasal korumalar altında olabilir.

**Kullanıcı olarak:**
- İçeriklerin telif hakkı durumunu kontrol etmek sizin sorumluluğunuzdadır
- İçerikleri izinsiz kopyalama, çoğaltma veya dağıtma yasak olabilir
- Bu aracın kullanımından doğabilecek tüm yasal sorumluluklar kullanıcıya aittir
- Geliştirici(ler), bu aracın kötüye kullanımından kaynaklanan herhangi bir zarardan sorumlu tutulamaz

Bu aracı kullanarak yukarıdaki koşulları kabul etmiş sayılırsınız.

## Lisans

MIT
