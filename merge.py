"""
PDF Birleştirici
pdf_output klasöründeki tüm PDF dosyalarını tek bir PDF olarak birleştirir.
"""

import os
import re
from pypdf import PdfReader, PdfWriter


def natural_sort_key(filename):
    """Doğal sıralama için key fonksiyonu (1, 2, 10 şeklinde sıralar)"""
    return [
        int(text) if text.isdigit() else text.lower()
        for text in re.split(r'(\d+)', filename)
    ]

# PDF'lerin bulunduğu klasör
PDF_OUTPUT_FOLDER = "./pdf_output"

# Birleştirilmiş PDF dosya adı
MERGED_FILENAME = "000_Birlestirilmis_Ders_Icerigi.pdf"


def merge_pdfs():
    """pdf_output klasöründeki tüm PDF'leri birleştir"""

    # Klasör var mı kontrol et
    if not os.path.exists(PDF_OUTPUT_FOLDER):
        print(f"Hata: '{PDF_OUTPUT_FOLDER}' klasörü bulunamadı!")
        return

    # PDF dosyalarını listele (birleştirilmiş dosya hariç)
    pdf_files = [
        f for f in os.listdir(PDF_OUTPUT_FOLDER)
        if f.endswith('.pdf') and f != MERGED_FILENAME
    ]

    if not pdf_files:
        print("Hata: Birleştirilecek PDF dosyası bulunamadı!")
        return

    # Dosya adına göre doğal sırala (1, 2, 10 şeklinde)
    pdf_files.sort(key=natural_sort_key)

    print("=" * 60)
    print("PDF Birleştirici")
    print("=" * 60)
    print(f"\n{len(pdf_files)} adet PDF dosyası bulundu:\n")

    # PDF'leri birleştir
    writer = PdfWriter()

    for i, pdf_file in enumerate(pdf_files, 1):
        pdf_path = os.path.join(PDF_OUTPUT_FOLDER, pdf_file)
        print(f"  [{i}/{len(pdf_files)}] {pdf_file}")
        try:
            reader = PdfReader(pdf_path)
            for page in reader.pages:
                writer.add_page(page)
        except Exception as e:
            print(f"      -> HATA: {e}")

    # Birleştirilmiş PDF'i kaydet
    output_path = os.path.join(PDF_OUTPUT_FOLDER, MERGED_FILENAME)

    print(f"\nBirleştiriliyor...")
    with open(output_path, "wb") as f:
        writer.write(f)

    # Dosya boyutunu göster
    file_size = os.path.getsize(output_path)
    size_mb = file_size / (1024 * 1024)

    print("\n" + "=" * 60)
    print(f"Tamamlandı!")
    print(f"Çıktı: {output_path}")
    print(f"Boyut: {size_mb:.2f} MB")
    print("=" * 60)


if __name__ == "__main__":
    merge_pdfs()
