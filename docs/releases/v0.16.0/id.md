Rituals **0.16.0**: **catatan program, tab Besok, dan statistik yang lebih lengkap**. Tidak ada yang perlu dilakukan: program yang ada tetap berlaku.

### Baru
1. **Catatan program dan blok.** Program bisa memiliki `notes` dan blok sebuah `note` (Markdown, opsional). Sesi terpandu kini dibuka dengan layar pembuka: nama program, catatan, instruksi ritual, ringkasan (blok · latihan · ~menit) dan *Mulai*. Tombol ⓘ menampilkan catatan lagi selama sesi, dan catatan blok muncul di atas latihan pertamanya. Editor visual punya kolom untuk masing-masing, dengan pratinjau.
2. **Tab Besok.** Di antara Hari ini dan Minggu, daftar hari berikutnya, hanya baca.
3. **Tab Sesi.** Setiap sesi menampilkan catatan program (dilipat jika panjang) dan tabel beban saat ini dengan sesi di maksimum, plus tautan ke kurva.
4. **Statistik.** Semua ritual yang dilacak ditampilkan, meski belum ada jadwal. Periode sebelum ritual dibuat diarsir dan tidak lagi dihitung. Tampilan baru *30 hari terakhir*: satu batang per hari, nilai sensor hari di akhir setiap hari.

### Perubahan
- Editor: *Tetap* dicentang jika repetisi minimum dan maksimum latihan sama; menghapus centang mempertahankan nilainya, dan JSON tidak berubah jika tidak ada yang diedit.
- Websocket: `rituals/stats` menerima `granularity` (`week` atau `day`) dan `days`; `rituals/today` menerima `offset` (1 = besok); `rituals/session` memberikan `instructions` dan `minutes`.
- Panduan pengguna dan README diperbarui.

### Persyaratan
- Home Assistant **2026.3** atau lebih baru.
