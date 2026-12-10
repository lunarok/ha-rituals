Rituals beta 6: **panel setelah pembaruan dan kalender yang memberi tahu apa yang harus dilakukan**. Anda tidak perlu melakukan apa pun.

### Perbaikan
1. **Panel atau kartu kosong setelah pembaruan.** Modul bersama `rituals-common.js` dimuat tanpa versi: peramban bisa menyimpan salinan lama dan merusak panel baru. Semua berkas kini disajikan di `/rituals_static/<version>/`: setiap versi mendapat alamat baru, dan berkas dapat di-cache dengan aman. Sumber daya Lovelace yang ditambahkan manual di `/rituals_static/` masih berfungsi untuk sementara (usang).
2. **Acara kalender memuat isi ritual.** Deskripsi kini berisi dosis, instruksi, ringkasan untuk sesi latihan dengan program (blok, latihan, perkiraan durasi) dan tautan, lalu baris status dalam bahasa server ("Belum dikerjakan", "Selesai pukul 08:12", "Ditunda hingga 08:45", "Dilewati", "Terlewat"). Penanda dan pengingat saja tidak punya baris status. Ekspos `calendar.rituals_<orang>` ke Assist untuk bertanya tentang hari Anda.

### Perubahan
- Ritual *N kali seminggu* tidak lagi tampil sebagai satu acara sepanjang minggu: satu acara per hari pada waktu pengingatnya (selama durasinya), untuk hari-hari saat ritual dikerjakan dan, selama target belum tercapai, hari ini dan sisa hari.

### Persyaratan
- Home Assistant **2026.3** atau lebih baru.
