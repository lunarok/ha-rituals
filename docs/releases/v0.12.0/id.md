Rituals **0.12.0**, rilis stabil pertama: **petunjuk dalam Markdown, editor program visual, dan bantuan saat ada yang salah**. Perubahan sejak 0.1.0-beta.7.

### Baru
1. **Petunjuk dalam Markdown.** Petunjuk ritual dan latihan tampil terformat di panel, kartu, dan sesi terpandu: tebal, miring, daftar, tautan, judul, dan kutipan. Kalender (dan Assist) menerima teks biasa yang rapi: `**Squat**` menjadi `Squat`, tautan menjadi `teks (url)`. Kolom *Petunjuk* di formulir menyebutkannya.
2. **Editor program visual.** Di tab **Sesi**, *Program* membuka editor: blok (jenis, istirahat), latihan (set, repetisi, per sisi, beban dan tingkat, progresi, istirahat, petunjuk dengan pratinjau, media), dipindah dengan panah, diduplikasi, atau dihapus. JSON tetap tersedia di tab kedua (tempel, unduh, muat berkas). Setiap perubahan diperiksa oleh Home Assistant: kesalahan tampil di bawah kolomnya dan menahan *Simpan*; sebelum menyimpan, editor menjelaskan dampaknya pada riwayat (latihan dihapus, pengenal baru, beban awal diubah padahal ada beban saat ini, tingkat saat ini dihapus) dan bisa mengatur beban baru. Sesi tanpa program menawarkan *Buat program*.
3. **Spanduk pembaruan.** Panel atau kartu yang tetap terbuka selama pembaruan menampilkan *Rituals telah diperbarui* dengan *Muat ulang*.
4. **Diagnostik** (nama, dosis, petunjuk, dan tautan disamarkan) dan **perbaikan**: layanan notifikasi seseorang tidak ditemukan, sumber dasbor usang.

### Perubahan
- Alamat tanpa versi `/rituals_static/` dihapus (usang sejak 0.1.0-beta.6). Jika sumber dasbor masih mengarah ke sana, sebuah perbaikan meminta Anda menghapusnya: kartu dimuat otomatis.
- README: tangkapan layar. Panduan: *Petunjuk dalam Markdown*, *Mengubah program*, dan pertanyaan baru.

### Persyaratan
- Home Assistant **2026.3** atau lebih baru.
