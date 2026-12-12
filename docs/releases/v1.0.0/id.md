Rituals **1.0.0**: versi mayor pertama, dengan dua perbaikan notifikasi. Tidak ada yang perlu dilakukan.

### Baru
1. **Rituals 1.0.** Semua yang dibangun sejak 0.12 (instruksi Markdown, editor program visual, stok konsumsi, statistik, variasi tingkat, catatan program, tab Besok, sesi per putaran) kini menjadi versi 1.0. Format (program, riwayat, ekspor) sudah stabil.

### Perubahan
- **Pengingat tidak lagi menumpuk.** Item yang tidak dijawab setelah pengingat dan tindak lanjutnya sendiri ditampilkan sekali lagi bersama pengingat ritual berikutnya, lalu keluar dari notifikasi. Sebelumnya, setiap item yang diabaikan tetap ada sampai akhir hari, dan notifikasi menjadi daftar panjang. Item tetap terbuka di panel dan daftar tugas, dan dihitung terlewat di akhir hari.
- **"Semua selesai" tidak lagi memunculkan notifikasi kembali.** Selesai pada beberapa baris kini menutup semuanya, lalu memperbarui ponsel sekali saja. Sebelumnya, notifikasi bisa langsung muncul lagi dengan item terbaru.
- Panduan pengguna: versi 1.0, dan cara item terlambat keluar dari notifikasi.
- Rilis berjalan sendiri ketika pull request yang di-merge mengubah versi di `manifest.json` (README).

### Persyaratan
- Home Assistant **2026.3** atau lebih baru.
