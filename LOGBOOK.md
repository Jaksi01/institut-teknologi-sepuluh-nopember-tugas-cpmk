# Logbook

Waktu pada foto diambil dari EXIF. Waktu pembuatan keluaran mengacu pada cap waktu berkas di folder proyek (WIB). Isi lanjutan dengan tanggal dan hasil sebenarnya; jangan menandai rencana sebagai hasil.

| Tanggal/waktu | Yang dikerjakan | Hasil singkat / bukti | Keputusan berikutnya |
|---|---|---|---|
| 2026-12-15, 14.52–15.19 WIB (EXIF) | Memotret foto utama dan foto pendamping NRP/tanggal | 12 foto utama dan 12 foto pendamping; EXIF pada file kamera asli mencatat tanggal/waktu pengambilan | Pastikan file kamera asli dipakai di `data/raw/` |
| 2026-12-15, 15.32–15.35 WIB (cap waktu salinan) | Menyimpan salinan `.jpeg` ke folder data | Salinan ini kemudian terdeteksi tanpa EXIF | Ganti dengan file kamera `.jpg` |
| 2026-12-23 | Memindahkan file kamera `.jpg` ke `data/raw/` dan mengaudit pasangan/EXIF | Audit: 12 foto utama, 12 bukti berpasangan, 12/12 foto utama punya EXIF (`outputs/data_audit.csv`) | Gunakan `.jpg` terbaru untuk eksperimen |
| 2026-12-23 | Menjalankan Telea, Navier–Stokes, dan LaMa pada mask 10%, 25%, 40% | 108 baris untuk 12 foto × 3 mask × 3 metode; LaMa berjalan di CPU. Metrik utama di `outputs/inpainting/metrics.csv` | Lengkapi metrik perseptual LPIPS |
| 2026-12-23, 03.58 WIB (cap waktu keluaran) | Menjalankan ablation radius Telea/Navier–Stokes pada foto 7, 8, dan 10 | 72 baris: 3 foto × 3 mask × 2 metode × 4 radius; tabel dan grafik di `outputs/ablation/` | Mahasiswa menafsirkan tren serta batasannya |
| 2026-12-23, 03.59 WIB (cap waktu keluaran) | Membuat grid dan crop zoom | 36 grid dan 36 zoom di `outputs/visuals/` | Pilih tiga kasus gagal dan tulis sebab/perbaikannya sendiri |
| 2026-12-23, 08.31 WIB (cap waktu keluaran) | Membuat paket lembar survei anonim | 9 lembar untuk foto 7, 8, 10 pada tiga ukuran mask; `survey_responses.csv` masih kosong | Minta minimal lima responden, lalu rekap pilihan |
| 2026-12-23, 09.17 WIB (cap waktu metrik) | Menambahkan LPIPS dari hasil PNG yang sudah ada | `metrics.csv` berisi 108 baris; `lpips_full` dan `lpips_mask` terisi seluruhnya | Gunakan tabel final untuk analisis |
| 2026-12-23, 09.33–09.51 WIB | Menulis draf hipotesis dan menambahkan hipotesis lanjutan setelah pengamatan awal | Tanggal draf dan tinjau tercatat di `HIPOTESIS.md`; eksperimen utama sudah terjadi lebih dahulu | Mahasiswa meninjau isi dan menulis perbandingan hipotesis-hasil dengan jujur |
| 2026-12-23, 10.14 WIB dan sesudahnya | Memasukkan pengamatan mahasiswa ke `KASUS_GAGAL.md` dan menautkan grid/zoom | Tiga kasus tercatat, yaitu foto 8 mask 25%, foto 3 mask 40%, dan foto 5 mask 10%. Usulan perbaikan tercantum. | Tinjau kesesuaian penyebab dan usulan dengan gambar saat demo. |
| 2026-12-23, 21.27–21.28 WIB (cap waktu berkas) | Menyiapkan 10 panel survei dengan foto berbeda dan label A/B/C | Enam panel mask 10%, dua panel 25%, dua panel 40%. Panel dan kunci privat tersimpan di `outputs/survey_google_form/`. | Gunakan panel untuk penilaian responden. |
| 2026-12-23, 21.56–22.14 WIB (cap waktu respons) | Mengumpulkan jawaban Google Form | CSV memuat 7 respons untuk masing-masing 10 kasus. | Cocokkan pilihan dengan kunci A/B/C. |
| 2026-12-23, 22.18 WIB (cap waktu rekap) | Menghitung suara dengan `analyze_survey.py` | LaMa mendapat 70 dari 70 pilihan. Ketujuh baris memiliki pola jawaban identik. Rekap tersedia di `outputs/survey_google_form/SURVEY_RESULTS.md` dan `survey_results_by_case.csv`. | Laporkan pola identik sebagai keterbatasan dan pastikan tiap respons berasal dari pengisian masing-masing. |
| 2026-12-23, 22.29 WIB (cap waktu PDF) dan 22.56 WIB (cap waktu PPT) | Memperbarui presentasi dengan hasil survei dan kesimpulan | Slide 14 memuat rekap survei dan catatan pola jawaban. PPTX dan PDF berada di `outputs/presentation/`. | Siapkan demo dengan input baru dan rekam video. |
| Berikutnya | Latihan demo, rekam video, dan siapkan tautan Git | Belum tercatat selesai | Catat waktu dan bukti setelah selesai. |

