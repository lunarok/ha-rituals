Rituals beta 7: **notifikasi gabungan yang menyebut kapan, dan hanya menandai yang jatuh tempo**. Tidak ada yang perlu Anda lakukan.

### Perbaikan
1. **Judul menampilkan jam pengingat yang memicunya**, bukan jam item tertua. Urutan baris: yang jatuh tempo sekarang, lalu pengingat ulang *(pengingat ulang)*, lalu kuota *(1/3 minggu ini)*. Item yang tertunda sejak tadi tetap memakai jamnya sendiri *(sejak 12:00)*.
2. **Kuota tidak lagi ikut terbawa.** Ritual *N kali per minggu* atau *N kali per hari* hanya ditambahkan pada pengingatnya sendiri (jam anjuran, pengingat ulang, eskalasi akhir minggu), bukan setiap kali ritual lain diingatkan.
3. **Semua selesai hanya menandai yang jatuh tempo sekarang** (pengingat saat ini dan pengingat ulangnya). Label *Semua selesai* hanya dipakai jika semua item yang tercantum akan dicentang; jika tidak, tombol menyebut apa yang dicentangnya.
4. Setelah *Semua selesai* atau *Tunda*, pembaruan berlangsung tanpa suara dan tidak kembali dengan item yang belum jatuh tempo. Penanda tidak pernah muncul di notifikasi.

### Perubahan
- Tombol (Android menampilkan paling banyak tiga):
  - satu item: *Selesai*, *Tunda*, *Lewati*;
  - beberapa item, semuanya jatuh tempo sekarang: *Semua selesai*, *Tunda*, *Buka*;
  - dua item yang tidak keduanya jatuh tempo sekarang: *✓ nama* untuk masing-masing, dan *Buka*;
  - lebih banyak item: *✓ nama* (atau *✓ N*) untuk yang jatuh tempo sekarang, *Tunda*, *Buka*.
- Panduan: *Notifikasi › Tombol* menjelaskan judul, urutan baris, dan tombol.

### Persyaratan
- Home Assistant **2026.3** atau lebih baru.
