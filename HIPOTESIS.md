# Hipotesis eksperimen inpainting

**Tanggal penulisan draf awal:** 23 Desember 2026, 09.33 WIB.
**Tanggal ditinjau dan direvisi:** 23 Desember 2026, 09.51 WIB.

**Catatan kronologi:** eksperimen utama dan ablation awal telah dijalankan sebelum dokumen hipotesis ini ditulis. Karena itu, hipotesis berikut tidak boleh diklaim sebagai praregistrasi untuk hasil tersebut. Gunakan sebagai dugaan kerja untuk analisis lanjutan atau eksperimen ulang, dan catat urutan ini dengan jujur di `LOGBOOK.md`.

## Dugaan yang akan diuji

1. **Mask kecil pada tepi atau garis sederhana.** Pada mask 10% yang menutup tepi sederhana, saya menduga Telea atau Navier–Stokes dapat mempertahankan kesinambungan lokal lebih baik daripada saat area yang sama berada pada tekstur rumit. Telea mengisi dari batas mask ke bagian dalam dengan fast marching, sedangkan Navier–Stokes menyebarkan informasi arah/gradien di sekitar area rusak. Saya menduga hasilnya tetap akan melemah ketika garis yang harus diteruskan panjang atau terputus oleh mask besar.

2. **Tekstur berulang dan mask besar.** Pada daun dan pola anyaman, terutama mask 25% dan 40%, saya menduga LaMa menghasilkan isian yang lebih masuk akal secara perseptual daripada dua metode klasik. Alasannya, LaMa memakai fast Fourier convolutions dengan receptive field yang mencakup konteks gambar secara luas dan dirancang untuk mask besar. Saya menduga Telea dan Navier–Stokes lebih mudah menghasilkan tekstur yang terlalu halus atau teregang karena keduanya mengandalkan informasi lokal di sekitar batas mask.

3. **Pengaruh luas mask.** Dari luas mask 10% ke 40%, saya menduga PSNR dan SSIM pada wilayah mask akan cenderung turun, sedangkan LPIPS akan cenderung naik untuk semua metode. Saya menduga penurunan kualitas klasik lebih besar ketika mask menghilangkan tekstur atau memutus struktur, karena informasi lokal yang tersedia untuk propagasi makin sedikit. Ini adalah dugaan; besarnya perubahan harus ditentukan dari tabel hasil.


## Variabel dan bukti yang dipakai

- Metode utama: Telea, Navier–Stokes, dan LaMa pretrained.
- Mask wajib: persegi 10%, 25%, dan 40% dari luas citra.
- Ablation: radius Telea/Navier–Stokes 1, 3, 5, dan 7 piksel pada tiga foto contoh.
- Bukti evaluasi: PSNR, SSIM, dan LPIPS pada seluruh citra serta crop mask; waktu proses; grid dan zoom visual.

## Hipotesis lanjutan berdasarkan pengamatan awal

**Status kronologi:** bagian ini dirumuskan setelah mahasiswa melihat hasil awal. Ini adalah hipotesis lanjutan untuk pemeriksaan/perbandingan berikutnya, bukan hipotesis praregistrasi untuk eksperimen yang sudah selesai.

> Pada mask 10% yang menutupi area dengan warna atau permukaan relatif seragam, saya menduga LaMa akan lebih sering dinilai realistis daripada Telea dan Navier–Stokes. Pada foto dengan tekstur atau detail yang lebih kompleks, saya menduga keunggulan visual LaMa tidak selalu muncul. Dugaan ini akan diperiksa per foto dan dikonfirmasi dengan penilaian responden serta metrik, bukan digeneralisasi ke semua citra.

**Tanggal ditambahkan:** 23 Desember 2026, 09.43 WIB.

**Pengamatan yang memunculkan dugaan ini:** LaMa tampak lebih realistis pada beberapa hasil mask 10%, terutama foto 10, 2, dan 7, tetapi tidak konsisten pada semua foto. Verifikasi bahwa contoh ini memang sesuai dengan grid yang akan dilampirkan.
