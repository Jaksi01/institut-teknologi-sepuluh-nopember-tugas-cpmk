# Tugas CPMK 4 — Inpainting (NRP berakhiran 030)

## Penugasan

- D1 = 0 (genap): Track I, inpainting.
- D2 = 3; 3 mod 3 = 0: pembanding klasik Navier–Stokes (`cv2.INPAINT_NS`).
- D3 = 0; 0 mod 3 = 0: mask persegi dengan luas 10%, 25%, dan 40%.
- Metode: Telea, Navier–Stokes, dan LaMa pretrained.

## Data

Foto utama dan foto bukti disimpan terpisah di `data/raw/`, dengan pola `foto8.jpg` dan `foto8_bukti.jpg`. Dataset saat ini berisi 12 pasangan; audit menemukan 12 dari 12 foto utama memiliki tag EXIF dan semua pasangan bukti tersedia. Foto asli dipindahkan langsung dari kamera/ponsel. Jangan membuat atau menambahkan EXIF secara manual.

Tidak ada orang lain yang terlihat pada foto yang digunakan, sehingga tidak diperlukan pernyataan izin dari orang lain.

## Instalasi dan reproduksi

Jalankan dari folder proyek:

```powershell
python -m pip install -r requirements.txt
python audit_data.py
python run_all.py
```

Pipeline lengkap menghasilkan keluaran utama, audit data, ablation, grid/zoom, lembar survei, dan ringkasan metrik di `outputs/summary_main.csv`, `outputs/summary_ablation.csv`, dan `outputs/RESULTS_SUMMARY.md`.

Jika Anda hanya ingin menghitung ulang tabel ringkasan dari hasil yang sudah ada:

```powershell
python summarize_results.py
```

Untuk uji cepat yang hanya menjalankan tiga metode utama, gunakan `python run_all.py --main-only`. Komponen tambahan dapat dijalankan terpisah:

```powershell
python ablation.py --images foto7.jpg foto8.jpg foto10.jpg
python build_visuals.py --images foto7.jpg foto8.jpg foto10.jpg
python build_survey.py
```

Mask ablation utama memakai radius 1, 3, 5, dan 7 piksel, pada foto tekstur `foto8`/`foto10` dan foto struktur `foto7`. Tabel serta grafik masuk ke `outputs/ablation/`.

## Lokasi hasil

- `outputs/inpainting/metrics.csv`: metrik utama untuk 12 foto, tiga ukuran mask, dan tiga metode.
- `outputs/ablation/`: tabel dan grafik pengaruh radius.
- `outputs/visuals/`: grid perbandingan dan crop zoom.
- `outputs/survey/`: lembar penilaian responden dan file respons.
- `outputs/data_audit.csv`: pemeriksaan pasangan foto bukti dan tag EXIF.
- `outputs/summary_main.csv`, `outputs/summary_ablation.csv`, dan `outputs/RESULTS_SUMMARY.md`: ringkasan metrik.
- `outputs/presentation/`: presentasi final dalam format PPTX dan PDF.

Demo menerima citra dan mask secara langsung:

```powershell
python demo.py --image "path\foto.jpg" --method telea navier_stokes lama --radius 3 --device cpu --output outputs\demo.png
```

`--method` menerima satu atau beberapa pilihan: `telea`, `navier_stokes`, dan `lama`. Jika `--mask` tidak diberikan, demo otomatis membuat mask persegi 10%, 25%, dan 40% di tengah gambar. Anda dapat memilih persentase tertentu, misalnya `--mask-percent 10 25`. File mask dan hasil tiap metode disimpan terpisah di folder keluaran. Jika memakai mask sendiri lewat `--mask`, ukurannya harus sama dengan citra; piksel putih/nonzero menandai area yang akan diisi.

## Catatan eksperimen

- Mask dibuat persegi dan diletakkan di tengah secara otomatis pada skrip utama; periksa posisi mask terhadap objek sebelum mengambil kesimpulan.
- Metrik utama: PSNR/SSIM/LPIPS pada seluruh citra dan area mask, waktu proses, serta perangkat. LPIPS memakai AlexNet dan dievaluasi pada 256×256 untuk membatasi RAM; LPIPS area mask dihitung dari crop mask.
- Data final saat ini berisi 12 foto kamera `.jpg` dan 12 foto bukti pendamping di `data/raw/`. Audit terakhir menemukan 12/12 pasangan bukti dan tag EXIF pada 12/12 foto utama (`outputs/data_audit.csv`). Hasil utama mencakup 12 foto × 3 ukuran mask × 3 metode (108 baris).
- Tuliskan hipotesis, analisis kegagalan, dan kesimpulan berdasarkan pemeriksaan Anda sendiri. Jangan mengklaim izin, hasil, atau metadata yang belum diverifikasi.
