Rituals **0.15.0**: **variasi latihan yang lebih sulit**. Tidak ada yang perlu dilakukan: program yang ada tetap berlaku.

### Baru
1. **Tingkat bisa berupa variasi yang lebih sulit.** Pada beban `level`, tingkat kini bisa berupa objek dengan `reps`, `instructions`, dan `media` sendiri (misalnya push-up dengan lutut 8–15, lalu push-up 5–10). Setiap kolom opsional dan menggantikan milik latihan selama tingkat itu menjadi beban saat ini. Nama biasa dan variasi bisa dicampur.
2. **Progresi per variasi.** Progresi ganda mengikuti rentang repetisi tingkat saat ini, dan usulan meminta memulai tingkat berikutnya dari minimumnya sendiri.
3. **Mode terpandu dan editor.** Mode terpandu menampilkan repetisi, instruksi, dan media tingkat saat ini, dan memulai tingkat baru dari minimumnya. Di editor visual, tombol di samping tingkat membuka detailnya.

### Perubahan
- `reps_min` dan `reps_max` sensor latihan mengikuti tingkat saat ini.
- Panduan pengguna: bagian baru tentang variasi yang lebih sulit. README diperbarui.

### Persyaratan
- Home Assistant **2026.3** atau lebih baru.
