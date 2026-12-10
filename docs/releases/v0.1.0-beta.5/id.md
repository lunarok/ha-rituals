Rituals beta 5: **perbaikan dan tambahan setelah uji coba nyata pertama**. Ritual yang sudah ada tetap berfungsi tanpa perlu dibuat ulang.

### Perbaikan
1. **Tidak ada apa pun sebelum ritual dibuat.** Ritual yang dibuat siang hari tidak lagi menampilkan jadwal pagi sebagai belum dikerjakan, tidak menghitungnya terlewat, dan tidak mengirim pengingat susulan. Ritual *N kali seminggu* yang dibuat di tengah minggu mendapat target proporsional minggu itu (`ceil(target × sisa hari / 7)`), dan hari pertama ritual *N kali sehari* tidak pernah terlewat. Masa jeda dengan sakelar *Aktif* juga tidak pernah terlewat. Ritual yang dibuat dengan versi sebelumnya dimulai dari penyelesaian tercatat paling awal, atau saat pembaruan.
2. **Penanda sederhana.** *Tidak dilacak* + profil *Tidak ada* kini diterima: ritual tampil di kalender dan, samar, di panel, tanpa notifikasi, item tugas, atau hitungan.
3. **Waktu indikatif kuota** di panel dan kartu: `~17:00` untuk kuota mingguan, pengingat berikutnya untuk kuota harian.
7. **`via_device` usang.** Perangkat ritual kini ditautkan ke orangnya lewat id perangkat: tidak ada lagi peringatan di log (penghapusan direncanakan di Home Assistant 2027.8).

### Tambahan
4. **Program:** `rest_seconds` opsional per blok dan per latihan (latihan > blok > program; dalam superset atau sirkuit, istirahat datang setelah latihan terakhir dalam satu putaran), dan `"per_side": true` untuk latihan satu sisi: mode terpandu meminta kiri dan kanan, `rituals.log_session` menerima `[kiri, kanan]` per set, dan progresi ganda mengikuti sisi yang lebih lemah. Repetisi tetap (`min` = `max`) menaikkan beban setelah `sessions_at_top` sesi di batas atas.
5. **Waktu berjangkar:** *Setiap hari* dan *Beberapa hari dalam seminggu* dapat mengikuti entitas berisi stempel waktu (sensor stempel waktu, `sun.sun` dengan `next_rising`…), dengan selisih dalam menit dan waktu cadangan. Penyelesaian tidak bergeser saat jangkar bergeser; sensor jatuh tempo berikutnya menampilkan jangkarnya.
6. **Eskalasi kuota mingguan:** opsi *Desak saat minggu mulai sempit*. Begitu sisa hari setelah hari ini tidak lebih banyak dari sisa kali (1 dari 3 pada hari Jumat), pengingat hari itu memakai profil *Mendesak*, dan panel menampilkan "tersisa 2 dalam 3 hari".
8. **Ringkasan mingguan:** `sensor.rituals_<orang>_week` mendapat `rituals` (selesai, jatuh tempo, dilewati, terlewat, dan beruntun per ritual), `sessions`, `period_start` dan `period_end`; baru `sensor.rituals_<orang>_last_week`, tetap pada minggu sebelumnya, untuk ringkasan hari Senin. Penanda dan pengingat saja tidak disertakan.

### Persyaratan
- Home Assistant **2026.3** atau lebih baru. Muat ulang halaman (atau kosongkan cache aplikasi pendamping) setelah memperbarui.
