Rituals **1.1.0**: Assist dan agen AI kini dapat menandai, melewati, menunda, dan menanyakan ritual Anda berdasarkan namanya.

### Baru
1. **Lewat suara dan obrolan.** Lima intent: menandai ritual selesai, melewatinya, menundanya, menambah stok asupan, dan menanyakan apa yang tersisa hari ini, apa yang direncanakan besok, atau bagaimana sebuah ritual (status, rentetan, waktu berikutnya, stok). Jawaban dalam bahasa Indonesia, Inggris, Prancis, Jerman, dan Spanyol.
2. **Agen AI** (agen percakapan dengan API Assist, server MCP) mendapatkannya sebagai alat begitu daftar tugas Rituals seseorang dipaparkan di *Asisten suara*. Tanpa nama orang dalam permintaan, orang milik pengguna yang berbicara didahulukan.
3. **Agen Assist bawaan**: contoh kalimat siap pakai di `docs/custom_sentences/<lang>/rituals.yaml`, untuk disalin ke `<config>/custom_sentences/<lang>/`.
4. **Opsi ritual baru *Asisten suara dan agen AI*** (aktif secara bawaan): matikan untuk menjauhkan ritual, misalnya obat, dari jangkauan intent.

### Perubahan
- Panduan pengguna: bagian baru "Assist dan agen AI".
- Tidak ada perubahan pada ritual yang ada: semuanya tetap dapat dijangkau sampai Anda mematikan opsi ini.

### Persyaratan
- Home Assistant **2026.3** atau lebih baru.
