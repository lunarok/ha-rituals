Rituals beta 3: **sesi latihan dengan progresi ganda**.

### Program
Ritual berjenis *sesi latihan* mengikuti program JSON: blok (tunggal, superset, sirkuit) latihan, masing-masing dengan set, rentang repetisi, dan beban (`weight` dalam kg atau lb, `level`, `bodyweight`, `time`). Impor dengan `rituals.import_program`; impor ulang akan menggantinya dan menyimpan riwayat latihan yang masih ada. Formatnya ada di panduan pengguna.

### Pencatatan dan kenaikan
- `rituals.log_session` mencatat repetisi setiap set (dan beban jika berubah) lalu menandai sesi selesai, atau *sebagian* jika ada set yang kurang.
- **Progresi ganda**: saat semua set mencapai batas atas rentang selama 2 sesi berturut-turut (dapat diatur per latihan), Rituals mengusulkan langkah berikutnya dan memulai lagi dari batas bawah. Tidak pernah otomatis: jawab dengan `rituals.accept_progression`; usulan yang ditolak akan muncul lagi nanti.
- `rituals.set_load` mengatur beban secara manual, dengan tanggal beban itu tercapai.
- `rituals.export` mengekspor program, riwayat sesi, dan kejadian (JSON atau CSV).
- Peristiwa `rituals_progression_proposed` memungkinkan otomasi memberi tahu Anda tentang usulan.

### Entitas
Satu sensor per latihan: beban saat ini, sejak kapan, sesi terakhir, dan kenaikan yang diusulkan. Riwayat sesi tidak pernah dihapus.

### Persyaratan
- Home Assistant **2026.3** atau lebih baru. Sesi dicatat lewat layanan sampai panel samping hadir.
