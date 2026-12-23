# Rekap metrik eksperimen

Angka berikut adalah rerata lintas foto pada setiap kondisi. PSNR/SSIM lebih tinggi menunjukkan kemiripan lebih besar; LPIPS lebih rendah menunjukkan jarak perseptual lebih kecil. Interpretasi visual dan kesimpulan akhir ditulis mahasiswa.

## Perbandingan utama

| Mask (%) | Metode | n foto | PSNR penuh | SSIM penuh | LPIPS penuh | PSNR mask | SSIM mask | LPIPS mask | Waktu (s) |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 | lama | 12 | 28.3426 | 0.849243 | 0.043328 | 20.339533 | 0.613951 | 0.362605 | 14.138583 |
| 10 | navier_stokes | 12 | 26.602917 | 0.955349 | 0.076063 | 16.603167 | 0.56112 | 0.581153 | 1.612367 |
| 10 | telea | 12 | 24.1991 | 0.952892 | 0.085847 | 14.199333 | 0.538325 | 0.629874 | 1.273842 |
| 25 | lama | 12 | 23.9406 | 0.80085 | 0.131996 | 18.351858 | 0.580264 | 0.46498 | 14.055917 |
| 25 | navier_stokes | 12 | 21.0528 | 0.885708 | 0.186597 | 15.032208 | 0.549015 | 0.596398 | 2.830383 |
| 25 | telea | 12 | 17.860208 | 0.875558 | 0.20844 | 11.839608 | 0.511669 | 0.666628 | 2.801733 |
| 40 | lama | 12 | 19.811508 | 0.744348 | 0.258934 | 15.948617 | 0.55227 | 0.56054 | 13.909717 |
| 40 | navier_stokes | 12 | 16.525308 | 0.805256 | 0.322503 | 12.546125 | 0.519743 | 0.641327 | 4.338592 |
| 40 | telea | 12 | 13.968617 | 0.792252 | 0.350395 | 9.989458 | 0.490519 | 0.700566 | 4.2543 |

## Ablation radius

| Metode | Radius (px) | n kasus | Rerata PSNR mask | Rerata SSIM mask |
|---|---:|---:|---:|---:|
| navier_stokes | 1 | 9 | 14.912611 | 0.354675 |
| navier_stokes | 3 | 9 | 15.336244 | 0.389912 |
| navier_stokes | 5 | 9 | 15.358678 | 0.391322 |
| navier_stokes | 7 | 9 | 15.393111 | 0.391216 |
| telea | 1 | 9 | 12.895011 | 0.227875 |
| telea | 3 | 9 | 12.811156 | 0.38705 |
| telea | 5 | 9 | 14.159333 | 0.390757 |
| telea | 7 | 9 | 14.666967 | 0.391531 |
