# Deklarasi penggunaan AI

| Kolom | Deklarasi |
|---|---|
| Alat | OpenAI Codex. Label model dan versi antarmuka perlu dicocokkan dengan riwayat penggunaan. |
| Tujuan | Memahami penugasan, membantu menulis dan memperbaiki kode, menyiapkan visualisasi, merekap angka, menata dokumen dan presentasi, serta membantu menyiapkan dan merekap survei. |
| Prompt utama | “tolong kerjakan yang masih belum selesai”; “coba kamu update lagi hipotesisnya dengan hipotesis terbaru saya”; “tolong tambahkan juga hasilnya ke ppt,buat kesimpulan berdasarkan hasil responden tersebut”. |
| Bagian dari AI | `run_all.py`, `demo.py`, `ablation.py`, `audit_data.py`, `add_lpips.py`, `build_visuals.py`, `build_survey.py`, `analyze_survey.py`, `requirements.txt`, draf README dan dokumen, serta presentasi. AI membantu menyusun draf hipotesis dan ringkasan perbandingan dengan hasil, menata catatan kasus gagal dari masukan mahasiswa, dan merangkum CSV survei. |
| Yang saya ubah melalui masukan | Saya memberikan pengamatan bahwa LaMa tampak lebih realistis pada beberapa foto dengan permukaan seragam dan mask 10%, serta mengoreksi pilihan kasus gagal menjadi foto 8, 3, dan 5. Saya meminta agar tiap panel survei memakai foto berbeda dengan pembagian 6 mask 10%, 2 mask 25%, dan 2 mask 40%. Perubahan berkas berdasarkan masukan tersebut dibantu AI. |

## Contoh saran AI yang kurang tepat

1. **Masalah.** LaMa gagal memuat checkpoint bertanda CUDA pada instalasi PyTorch yang berjalan di CPU. Saran awal belum menangani pemetaan checkpoint ke CPU.  
   **Cara mendeteksi.** Pesan error menunjukkan masalah backend CUDA ketika `SimpleLama()` memuat model.  
   **Perbaikan.** Pemuatan TorchScript diarahkan ke `map_location=torch.device("cpu")` dan model dijalankan pada CPU.

2. **Masalah.** Panduan awal menyebut folder hasil survei belum ditemukan, padahal gambar sudah diunggah ke Drive.  
   **Cara mendeteksi.** Tampilan Drive memperlihatkan PNG di `outputs/survey_google_form/`.  
   **Perbaikan.** Skrip pencarian folder diperbarui agar mencari panel di subfolder proyek. Pengguna juga perlu menyalin versi terbaru ke Apps Script.

## Catatan peninjauan

Foto utama dan bukti NRP berasal dari pemotretan mahasiswa. Jawaban survei berasal dari CSV Google Form yang diberikan mahasiswa. Rekap menunjukkan 7 respons dengan pola identik, sehingga penafsirannya perlu hati-hati. Hipotesis ditulis setelah eksperimen awal, sesuai kronologi di `HIPOTESIS.md`.

Mahasiswa perlu memastikan label versi alat dan pernyataan kontribusi di atas sesuai penggunaan sebenarnya, serta mampu menjelaskan kode dan analisis saat demo.
