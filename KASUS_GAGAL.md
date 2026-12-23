# Kasus gagal

Grid menampilkan foto acuan, masukan bermask, dan hasil tiga metode. Zoom memperbesar area mask.

## Kasus 1 — foto 8, mask 25%

**Grid perbandingan**

![Foto 8, mask 25%, grid perbandingan](outputs/visuals/foto8_mask_25_grid.png)

**Zoom area mask**

![Foto 8, mask 25%, zoom area mask](outputs/visuals/foto8_mask_25_zoom.png)

- Pengamatan Anda: gambar tampak kabur dan persegi area mask masih terlihat.
- Metode yang paling jelas menunjukkan gejala: Telea dan Navier-Stokes.
- Penyebab yang Anda kaitkan dengan teori: objek daun yang terlalu kecil.
- Perbaikan yang akan dicoba: Gunakan crop beresolusi lebih tinggi di sekitar mask.

## Kasus 2 — foto 3, mask 40%

**Grid perbandingan**

![Foto 3, mask 40%, grid perbandingan](outputs/visuals/foto3_mask_40_grid.png)

**Zoom area mask**

![Foto 3, mask 40%, zoom area mask](outputs/visuals/foto3_mask_40_zoom.png)

- Pengamatan Anda: bagian hasil tampak terpotong, masih kabur, dan area persegi mask masih terlihat. LaMa paling mendekati realistis; Telea dan Navier–Stokes masih kurang realistis.
- Penyebab yang Anda kaitkan dengan teori: bagian objek ada yang terpotong.
- Perbaikan yang akan dicoba: Coba crop beresolusi lebih tinggi yang tetap menyertakan konteks objek di sekitar mask..

## Kasus 3 — foto 5, mask 10%

**Grid perbandingan**

![Foto 5, mask 10%, grid perbandingan](outputs/visuals/foto5_mask_10_grid.png)

**Zoom area mask**

![Foto 5, mask 10%, zoom area mask](outputs/visuals/foto5_mask_10_zoom.png)

- Pengamatan Anda: bagian gambar tampak terpotong.
- Metode yang paling jelas menunjukkan gejala: Telea dan Navier-Stokes.
- Penyebab yang Anda kaitkan dengan teori: Sebagian objek ada yang hilang.
- Perbaikan yang akan dicoba: gunakan LaMa untuk area yang memotong objek, atau tempatkan mask pada posisi yang menyisakan lebih banyak petunjuk bentuk di sekelilingnya.
