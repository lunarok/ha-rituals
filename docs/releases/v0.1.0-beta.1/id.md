Pratinjau pertama **Rituals**, pelacak kebiasaan dan rutinitas kesejahteraan untuk Home Assistant. Beta ini meletakkan fondasi: pengingat lewat notifikasi, sesi latihan, dan panel samping hadir di versi berikutnya.

### Orang dan ritual
Tambahkan satu entri per orang (`person.*`), lalu satu **ritual** per subentri: jenis (*asupan*, *sesi latihan*, *aktivitas*), ritme (setiap hari pada waktu tetap, hari tertentu dalam seminggu, N kali sehari tanpa waktu tetap, N kali seminggu pada hari fleksibel), profil pengingat (tidak ada, sederhana, gigih, malam), dan apakah penyelesaian **dipantau** (mati: hanya pengingat, tidak ada yang dicentang).

### Entitas
- `todo.rituals_<orang>`: daftar hari ini, centang item untuk menandainya selesai (dari Assist, ubin, dan aplikasi).
- `calendar.rituals_<orang>`: kejadian lampau dan mendatang.
- `sensor.rituals_<orang>_today` dan `_week`: persentase penyelesaian; kuota mingguan di atribut.
- Per ritual: jatuh tempo berikutnya, rentetan, dan sakelar *Aktif* untuk menjedanya.

### Layanan
`rituals.complete`, `rituals.skip`, `rituals.snooze`: per kejadian, per ritual, atau untuk seseorang (semua yang jatuh tempo sekarang).

### Bukan diffuser parfum
Integrasi ini (`rituals`) tidak terkait dengan *Rituals Perfume Genie* (`rituals_perfume_genie`); keduanya dapat dipasang berdampingan.

### Persyaratan
- Home Assistant **2026.3** atau lebih baru (ikon disertakan dengan integrasi).
- Antarmuka dalam bahasa Inggris dan Prancis.
