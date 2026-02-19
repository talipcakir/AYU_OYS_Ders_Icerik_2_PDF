"""
OYS Ders İçeriği PDF Exporter
Ahmet Yesevi Üniversitesi OYS sisteminden ders içeriklerini PDF olarak dışa aktarır.
"""

import os
import time
import base64
import json
import re
import requests
import urllib3
from urllib.parse import unquote

# SSL uyarılarını sustur
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

# PDF'lerin kaydedileceği klasör
PDF_OUTPUT_FOLDER = "./pdf_output"

# Windows dosya adlarında geçerli olmayan karakterler
INVALID_CHARS = ['<', '>', ':', '"', '/', '\\', '|', '?', '*']

# ChromeDriver path'i global olarak sakla
CHROMEDRIVER_PATH = None


def setup_browser(headless=False):
    """Chrome tarayıcı başlat"""
    global CHROMEDRIVER_PATH

    chrome_options = Options()
    if headless:
        chrome_options.add_argument('--headless=new')
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--start-maximized')
    chrome_options.add_argument('--window-size=1920,1080')

    if CHROMEDRIVER_PATH is None:
        CHROMEDRIVER_PATH = ChromeDriverManager().install()

    service = Service(CHROMEDRIVER_PATH)
    driver = webdriver.Chrome(service=service, options=chrome_options)
    return driver


def inject_export_button(driver):
    """Sayfaya sağ üste PDF Export butonu inject et"""
    button_js = """
    if (!document.getElementById('pdfExportBtn')) {
        var btn = document.createElement('button');
        btn.id = 'pdfExportBtn';
        btn.innerHTML = 'PDF\\'e Çevir';
        btn.style.cssText = `
            position: fixed;
            top: 10px;
            right: 10px;
            z-index: 999999;
            padding: 12px 24px;
            background: #007bff;
            color: white;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            font-size: 16px;
            font-weight: bold;
            box-shadow: 0 4px 6px rgba(0,0,0,0.3);
        `;
        btn.onmouseover = function() { this.style.background = '#0056b3'; };
        btn.onmouseout = function() { this.style.background = '#007bff'; };
        btn.onclick = function() {
            window.pdfExportTriggered = true;
            btn.innerHTML = 'İşleniyor...';
            btn.disabled = true;
            btn.style.background = '#6c757d';
        };
        document.body.appendChild(btn);
        window.pdfExportTriggered = false;
    }
    """
    driver.execute_script(button_js)


def inject_button_to_all_windows(driver):
    """Tüm açık pencerelere/sekmelere buton inject et (sadece aktif pencereye)"""
    try:
        # Sadece aktif pencereye inject et, tab değiştirme
        inject_export_button(driver)
    except:
        pass


def check_button_triggered_current_window(driver):
    """Aktif pencerede butona tıklanıp tıklanmadığını kontrol et."""
    try:
        triggered = driver.execute_script("return window.pdfExportTriggered === true;")
        if triggered:
            print(f"    Buton tıklandı: {driver.title}")
            return True
    except:
        pass
    return False


def extract_urls_from_page(driver):
    """Sayfadan ders içeriği URL'lerini çıkar (get_oys_src.js mantığı)"""
    extract_js = """
    const onclickElements = Array.from(document.querySelectorAll('[onclick]'));
    const dersIcerikCalls = onclickElements.filter(el =>
        el.getAttribute('onclick').includes('ders_icerik.loadDetailContent')
    );

    const srcList = dersIcerikCalls.map(el => {
        const onclickValue = el.getAttribute('onclick');
        const match = onclickValue.match(/ders_icerik\\.loadDetailContent\\(([^)]+)\\)/);
        if (!match) return null;

        const params = match[1].split(',').map(p => p.trim().replace(/^['"]|['"]$/g, ''));
        const [DP, dersManifest, manifestKey, , dId] = params;

        const ss = el.getAttribute('data-ss') || '229';
        const AppToken = new URLSearchParams(window.location.search).get('AppToken') || 'null';

        const src = `https://oys.yesevi.edu.tr/index.php?Reque=dersIcerikView&dersManifest=${encodeURIComponent(dersManifest)}&manifestKey=${encodeURIComponent(manifestKey)}&DP=${encodeURIComponent(DP)}&ss=${encodeURIComponent(ss)}&dId=${encodeURIComponent(dId)}&AppToken=${encodeURIComponent(AppToken)}`;

        const title = el.querySelector('.title') ? el.querySelector('.title').innerText : 'Untitled';

        return {
            title: title,
            url: src
        };
    }).filter(Boolean);

    return srcList;
    """
    return driver.execute_script(extract_js)


def process_titles(url_list):
    """
    Title'ları numaralandır:
    - Numarasız başlıklar "0" ile numaralandırılsın
    - "Bölüm " metni silinsin
    - Numara olanlar "." karakterine kadar ana numara olsun
    - Sonraki numarasızlar o ana numarayla numaralandırılsın
    """
    processed = []
    current_main_number = "0"
    sub_counter = 1

    for item in url_list:
        title = item['title'].strip()
        url = item['url']

        # "Bölüm " metnini sil
        if title.startswith("Bölüm "):
            title = title[6:].strip()

        # Başta numara var mı kontrol et (örn: "1:", "1.1", "1.1.1")
        match = re.match(r'^(\d+(?:\.\d+)*)[.:]?\s*(.*)$', title)

        if match:
            # Numara var
            number_part = match.group(1)
            text_part = match.group(2).strip()

            # Ana numarayı güncelle (ilk "." öncesi)
            main_num = number_part.split('.')[0]
            current_main_number = main_num
            sub_counter = 1

            # Title'ı yeniden oluştur
            new_title = f"{number_part} {text_part}" if text_part else number_part
        else:
            # Numara yok, mevcut ana numarayla numaralandır
            new_title = f"{current_main_number}.{sub_counter} {title}"
            sub_counter += 1

        processed.append({
            'title': new_title,
            'url': url,
            'original_title': item['title']
        })

    return processed


def is_quiz_page(driver):
    """
    Sayfa quiz sayfası mı kontrol et:
    - Sayfa içeriğinde "Sınava başlamak için başla butonuna tıklayınız." varsa
    - VEYA guizno div'i varsa
    """
    check_js = """
    // Sayfa içeriğinde sınav metni var mı?
    const pageText = document.body.innerText || '';
    const hasQuizText = pageText.includes('Sınava başlamak için başla butonuna tıklayınız');

    // guizno div'i var mı?
    const guiznoDiv = document.getElementById('guizno');
    const hasGuizno = guiznoDiv !== null && guiznoDiv.innerHTML.trim() !== '';

    return hasQuizText || hasGuizno;
    """
    try:
        return driver.execute_script(check_js)
    except:
        return False


def get_quiz_data(driver, session):
    """
    guizno div'indeki URL'ye gidip quiz JSON'ı çek
    Frame içindeki guizno div'inde tam URL var: /index.php?Reque=dersIcerikView&...&ss=229quiz10.txt
    Bu URL'ye gidince txt içinde JSON dönüyor
    """
    try:
        # Frame'e geç (içerik frame'de açılıyor)
        frames = driver.find_elements(By.TAG_NAME, "iframe")
        guizno_content = None

        # Önce ana sayfada dene
        guizno_js = """
        var guizno = document.getElementById('guizno');
        if (guizno) {
            return guizno.innerHTML;
        }
        return null;
        """
        guizno_content = driver.execute_script(guizno_js)

        # Ana sayfada yoksa frame'lerde ara
        if not guizno_content:
            for frame in frames:
                try:
                    driver.switch_to.frame(frame)
                    guizno_content = driver.execute_script(guizno_js)
                    if guizno_content:
                        break
                    driver.switch_to.default_content()
                except:
                    driver.switch_to.default_content()

        # Frame'den çık
        try:
            driver.switch_to.default_content()
        except:
            pass

        if not guizno_content:
            return None

        # URL'yi parse et
        # Format: <!-- BURAYA TEST NUMARASI GİRİLECEK-->/index.php?...<!-- BURAYA TEST NUMARASI GİRİLECEK-->
        url_match = re.search(r'<!--[^>]+-->([^<]+)<!--', guizno_content)
        if not url_match:
            return None

        quiz_path = url_match.group(1).strip()
        # HTML entities decode
        quiz_path = quiz_path.replace('&amp;', '&')

        # Tam URL'yi oluştur (guizno'daki path'i kullan)
        quiz_url = f"https://oys.yesevi.edu.tr{quiz_path}"

        print(f"        -> Quiz URL: {quiz_url}")

        # Quiz URL'sine git ve JSON'ı çek
        response = session.get(quiz_url)
        if response.status_code == 200:
            # txt içinde JSON var
            content = response.text.strip()
            try:
                return json.loads(content)
            except:
                # Belki direkt JSON objesi
                try:
                    return response.json()
                except:
                    print(f"        -> JSON parse hatası, içerik: {content[:200]}...")
                    return None

    except Exception as e:
        print(f"        -> Quiz çekme hatası: {e}")

    return None


def format_quiz_for_pdf(quiz_data):
    """Quiz verilerini PDF'e eklenecek HTML formatına çevir"""
    if not quiz_data or 'quiz' not in quiz_data:
        return ""

    html = """
    <div style="page-break-before: always; padding: 20px; font-family: Arial, sans-serif;">
        <h2 style="color: #333; border-bottom: 2px solid #007bff; padding-bottom: 10px;">
            Değerlendirme Soruları
        </h2>
    """

    for i, q in enumerate(quiz_data['quiz'], 1):
        html += f"""
        <div style="margin: 20px 0; padding: 15px; background: #f8f9fa; border-radius: 8px;">
            <p style="font-weight: bold; color: #333;">
                <span style="color: #007bff;">Soru {i}:</span> {q['question']}
            </p>
            <ul style="list-style-type: none; padding-left: 20px;">
        """

        for key, value in q['option'].items():
            is_answer = key.lower() == q['ans'].lower()
            style = "color: #28a745; font-weight: bold;" if is_answer else "color: #666;"
            marker = "✓" if is_answer else "○"
            html += f"""
                <li style="{style} margin: 5px 0;">
                    {marker} {key.upper()}) {value}
                </li>
            """

        html += f"""
            </ul>
            <p style="color: #28a745; font-size: 14px; margin-top: 10px;">
                <strong>Doğru Cevap:</strong> {q['ans'].upper()}
            </p>
        </div>
        """

    html += "</div>"
    return html


def create_pdf(driver, url, title, output_folder, quiz_html=""):
    """Sayfayı PDF olarak kaydet"""
    driver.get(url)

    # Sayfanın yüklenmesini bekle
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.TAG_NAME, "body"))
    )
    time.sleep(2)

    # Quiz HTML varsa sayfaya ekle
    if quiz_html:
        # Escape backticks and backslashes for JS template literal
        escaped_html = quiz_html.replace('\\', '\\\\').replace('`', '\\`').replace('${', '\\${')
        inject_quiz_js = f"""
        var quizDiv = document.createElement('div');
        quizDiv.innerHTML = `{escaped_html}`;
        document.body.appendChild(quizDiv);
        """
        driver.execute_script(inject_quiz_js)
        time.sleep(1)

    # PDF oluştur
    pdf_data = driver.execute_cdp_cmd("Page.printToPDF", {
        "printBackground": True,
        "preferCSSPageSize": True
    })

    if 'data' in pdf_data:
        pdf_bytes = base64.b64decode(pdf_data['data'])

        # Dosya adını güvenli hale getir
        safe_title = title
        for char in INVALID_CHARS:
            safe_title = safe_title.replace(char, "_")

        # PDF kaydet
        pdf_path = os.path.join(output_folder, f"{safe_title}.pdf")
        with open(pdf_path, "wb") as f:
            f.write(pdf_bytes)

        return pdf_path

    return None


def transfer_cookies_to_session(driver):
    """Selenium çerezlerini requests session'a aktar"""
    session = requests.Session()
    session.verify = False  # SSL doğrulamayı kapat
    selenium_cookies = driver.get_cookies()
    for cookie in selenium_cookies:
        session.cookies.set(cookie['name'], cookie['value'], domain=cookie.get('domain', ''))
    return session


def main():
    # Çıktı klasörünü oluştur
    os.makedirs(PDF_OUTPUT_FOLDER, exist_ok=True)

    print("=" * 60)
    print("OYS Ders İçeriği PDF Exporter")
    print("=" * 60)

    # Tarayıcıyı başlat (GUI ile)
    print("\n[1/5] Chrome tarayıcı başlatılıyor...")
    driver = setup_browser(headless=False)

    try:
        # OYS sitesini aç
        print("[2/5] OYS sitesi açılıyor...")
        driver.get("https://oys.yesevi.edu.tr")

        print("\n" + "=" * 60)
        print("KULLANICI İŞLEMLERİ:")
        print("1. Lütfen OYS'ye giriş yapın")
        print("2. PDF almak istediğiniz dersin içerik sayfasına gidin")
        print("   (Sol tarafta ders başlıklarının listelendiği sayfa)")
        print("3. Sağ üstteki 'PDF'e Çevir' butonuna tıklayın")
        print("=" * 60 + "\n")

        # Buton inject etmek için sayfa değişikliklerini izle
        last_url = ""
        known_windows = set(driver.window_handles)
        inject_counter = 0

        while True:
            try:
                # Yeni tab açıldı mı kontrol et
                current_windows = set(driver.window_handles)
                new_windows = current_windows - known_windows

                if new_windows:
                    # Yeni tab açıldı, ona geç
                    for new_window in new_windows:
                        driver.switch_to.window(new_window)
                        time.sleep(0.5)  # Sayfanın yüklenmesini bekle
                        inject_export_button(driver)
                        print(f"    Yeni tab tespit edildi: {driver.title[:50]}...")
                    known_windows = current_windows

                current_url = driver.current_url

                # URL değiştiyse veya her 5 döngüde bir butonu inject et
                inject_counter += 1
                if current_url != last_url or inject_counter >= 5:
                    inject_export_button(driver)
                    last_url = current_url
                    inject_counter = 0

                # Aktif pencerede butona tıklanıp tıklanmadığını kontrol et
                if check_button_triggered_current_window(driver):
                    break

            except Exception as e:
                pass
            time.sleep(0.5)

        print("[3/5] URL'ler çıkarılıyor...")
        print(f"    Aktif sayfa: {driver.current_url}")

        url_list = extract_urls_from_page(driver)

        if not url_list:
            print("\nHata: Hiç ders içeriği bulunamadı!")
            print("NOT: Butona ders içerik LİSTESİNİN olduğu sayfada basmanız gerekiyor.")
            print("     (Sol tarafta ders başlıklarının listelendiği sayfa)")
            input("\nÇıkmak için Enter'a basın...")
            return

        print(f"    {len(url_list)} adet ders içeriği bulundu.")

        # Title'ları işle
        print("[4/5] Başlıklar numaralandırılıyor...")
        processed_list = process_titles(url_list)

        # Çerezleri al ve session oluştur
        session = transfer_cookies_to_session(driver)
        cookies = driver.get_cookies()

        # GUI'yi kapat, headless'a geç
        print("\n[*] Tarayıcı arka plana alınıyor...")
        driver.quit()

        # Headless tarayıcı başlat
        driver = setup_browser(headless=True)

        # Çerezleri yeni tarayıcıya aktar
        driver.get("https://oys.yesevi.edu.tr")
        for cookie in cookies:
            try:
                # expiry alanını kaldır (bazen sorun çıkarıyor)
                cookie_to_add = {k: v for k, v in cookie.items() if k != 'expiry'}
                driver.add_cookie(cookie_to_add)
            except:
                pass

        # PDF oluşturma
        print(f"[5/5] PDF'ler oluşturuluyor...")

        for i, item in enumerate(processed_list, 1):
            title = item['title']
            url = item['url']
            original_title = item['original_title']

            print(f"    [{i}/{len(processed_list)}] {title}")

            # Sayfaya git
            driver.get(url)
            time.sleep(2)

            # Quiz kontrolü - sayfa içeriğini veya title'ı kontrol et
            quiz_html = ""
            title_lower = original_title.lower()

            if "değerlendirme" in title_lower or is_quiz_page(driver):
                print(f"        -> Quiz sayfası tespit edildi, sorular çekiliyor...")
                quiz_data = get_quiz_data(driver, session)
                if quiz_data:
                    quiz_html = format_quiz_for_pdf(quiz_data)
                    quiz_count = len(quiz_data.get('quiz', []))
                    print(f"        -> {quiz_count} soru bulundu ve PDF'e eklenecek.")
                else:
                    print(f"        -> Quiz verisi alınamadı.")

            # PDF oluştur
            pdf_path = create_pdf(driver, url, title, PDF_OUTPUT_FOLDER, quiz_html)
            if pdf_path:
                print(f"        -> Kaydedildi: {os.path.basename(pdf_path)}")
            else:
                print(f"        -> HATA: PDF oluşturulamadı!")

        print("\n" + "=" * 60)
        print(f"İşlem tamamlandı! PDF'ler '{PDF_OUTPUT_FOLDER}' klasörüne kaydedildi.")
        print("=" * 60)

    except Exception as e:
        print(f"\nHata oluştu: {e}")
        import traceback
        traceback.print_exc()

    finally:
        try:
            driver.quit()
        except:
            pass


if __name__ == "__main__":
    main()
