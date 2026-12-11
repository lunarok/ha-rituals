Rituals **0.17.0**: **superset dan sirkuit per putaran** di sesi terpandu. Tidak ada yang perlu dilakukan: program dan riwayat tidak berubah.

### Baru
1. **Rencana yang dihitung Home Assistant.** Sesi terpandu kini menampilkan satu set per layar. Superset atau sirkuit berjalan per putaran (A1 set 1, A2 set 1, istirahat, A1 set 2…); blok single tetap latihan demi latihan. Setiap layar menunjukkan blok dan putaran (*Blok A · Putaran 2/3*) dan titik untuk set yang sudah selesai di blok.
2. **Istirahat di waktu yang tepat.** Setelah latihan terakhir setiap putaran (istirahat blok, jika tidak ada istirahat program), dengan pengatur waktu yang mulai sendiri, langkah berikutnya, *Lewati istirahat* dan *+15 dtk*; di dalam putaran, *Lanjut: A2 …*. Getaran atau bunyi di akhir jika browser mengizinkan.
3. **Satu penghitung per set**, terisi otomatis dengan set yang sama dari sesi sebelumnya, jika tidak set sebelumnya, jika tidak batas bawah rentang; pengatur waktu usaha untuk latihan `time`. *Lewati set ini* selain *Lewati latihan ini*; *Sebelumnya* menyimpan nilai.
4. **Ringkasan sebelum menyimpan**: semua set, bisa diubah, lalu *Simpan sesi*.
5. **Urutan sesi** di layar pembuka: *Per putaran* atau *Latihan demi latihan*, diingat di perangkat.
6. **Layar tetap menyala** selama sesi (Screen Wake Lock). Menutup meminta konfirmasi sebelum set hilang; sesi yang belum disimpan dapat dilanjutkan dalam satu jam.

### Perubahan
- `rituals/session` mengembalikan `plan` dan `plan_by_exercise`; `log_session` dan riwayat tidak berubah.
- Panduan pengguna: bagian baru *Superset dan sirkuit*. README diperbarui.

### Persyaratan
- Home Assistant **2026.3** atau lebih baru.
