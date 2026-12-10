# Rituals: panduan pengguna

> **Status:** versi 0.1 (beta). Program latihan, panel samping, dan kartu
> dasbor hadir di versi berikutnya. Panduan ini diperbarui di setiap rilis.

## Apa yang dilakukan integrasi ini

Rituals mengikuti hal-hal kecil yang ingin Anda lakukan secara rutin:
**asupan** (suplemen, pengobatan), **sesi latihan**, dan **aktivitas**
(pernapasan, peregangan, berjalan…). Integrasi ini mengingatkan Anda pada
waktu yang tepat, dalam satu notifikasi, dan menghitung apa yang selesai,
dilewati, atau terlewat.

Setiap ritual menghasilkan **kejadian** bertanggal. Sebuah kejadian bisa
*belum*, *selesai*, *ditunda*, *dilewati*, atau *terlewat* (setelah harinya
berakhir, atau minggunya untuk kuota mingguan).

## Memulai

### Tambah orang

*Pengaturan → Perangkat & layanan → Tambah integrasi → Rituals*, lalu pilih
seseorang (`person.*`). Setiap orang di rumah memiliki entri sendiri,
dengan ritual, notifikasi, dan riwayatnya sendiri.

Lalu buka *Konfigurasi* pada entri orang tersebut untuk memilih **layanan
notifikasi** (aplikasi Companion miliknya) dan pengaturan pengingat.

### Tambah ritual

Pada entri orang tersebut, *Tambah ritual*. Tiga langkah:

1. nama, jenis, ritme, profil pengingat, dan *Pantau penyelesaian*;
2. jadwal: waktu, hari, atau jumlah kali, sesuai ritme;
3. detail: dosis dan petunjuk untuk asupan, durasi dan tautan (audio
   terpandu, video) untuk aktivitas.

Setiap ritual adalah perangkat dengan entitasnya sendiri. *Ubah ritual*
mengubahnya kapan saja.

## Jenis dan ritme

Sebuah ritual menggabungkan **jenis** (apa) dan **ritme** (kapan).

| Ritme | Contoh | Pengingat |
|---|---|---|
| Setiap hari | 08:00 dan 19:00 | di setiap waktu |
| Hari tertentu dalam seminggu | Senin, Rabu, Jumat pukul 18:00 | di setiap waktu, pada hari-hari itu |
| N kali sehari | 3 kali, tanpa waktu tetap | pada waktu pengingat opsional |
| N kali seminggu | 3 kali, hari fleksibel | pada waktu pengingat, di hari yang belum dilakukan |

Untuk *N kali sehari* dan *N kali seminggu*, kejadiannya adalah penghitung
(0…N) untuk hari atau minggu tersebut.

## Profil pengingat dan pemantauan

| Profil | Notifikasi | Pengingat ulang |
|---|---|---|
| Tidak ada | tidak | tidak |
| Sederhana | ya | tidak |
| Gigih | ya | ya (bawaan 15 dan 45 menit) |
| Malam | ya, tanpa suara | tidak |

**Pantau penyelesaian** menentukan apakah ritual dihitung:

- *nyala*: ritual ada di daftar hari ini, memiliki tombol *Selesai*, dan
  kejadian yang dilewati dihitung **tidak selesai** dalam persentase dan
  rentetan;
- *mati*: hanya pengingat. Muncul sekali di notifikasi dan hilang pada
  pembaruan berikutnya; tidak ada yang dicentang dan tidak pernah dihitung.

Ritual tanpa pengingat dan tanpa pemantauan tidak akan melakukan apa pun:
formulir menolaknya.

## Notifikasi

Rituals menyimpan **paling banyak satu notifikasi** per orang di ponsel.
Saat ada yang jatuh tempo, notifikasi mencantumkan semua yang jatuh tempo
sekarang, termasuk yang jatuh tempo dalam **jendela pengelompokan** (bawaan
5 menit) dan yang sedang diingatkan ulang. Setiap pengingat baru
**menggantikan** notifikasi alih-alih menambah yang baru. Mencentang item,
dari mana pun, memperbaruinya **tanpa suara**, atau menghapusnya jika tidak
ada yang tersisa.

### Tombol

- Beberapa item: *Semua selesai*, *Tunda*, *Buka*.
- Satu item: *Selesai*, *Tunda*, *Lewati*.

Durasi penundaan diatur di opsi orang tersebut (bawaan 30 menit). *Buka*
menampilkan daftar hari ini milik orang tersebut.

### Jam tenang dan privasi

Pengingat yang jatuh pada **jam tenang** ditunda hingga akhir jam tenang,
digabung dalam satu notifikasi. *Sembunyikan detail di layar kunci* membuat
notifikasi menjadi privat di Android: isinya tampil setelah ponsel dibuka.

## Entitas

| Entitas | Isi |
|---|---|
| `todo.rituals_<orang>` | daftar hari ini: centang item untuk menandainya selesai |
| `calendar.rituals_<orang>` | kejadian lampau dan mendatang |
| `sensor.rituals_<orang>_today` | persentase penyelesaian hari ini, dengan daftar yang belum dan sudah selesai |
| `sensor.rituals_<orang>_week` | persentase penyelesaian minggu ini, dengan kuota mingguan |
| per ritual | jatuh tempo berikutnya, rentetan, sakelar *Aktif* untuk menjedanya |

## Layanan

| Layanan | Efek |
|---|---|
| `rituals.complete` | menandai selesai |
| `rituals.skip` | melewati |
| `rituals.snooze` | menunda pengingat (menit) |

Setiap layanan menargetkan sebuah kejadian (`occurrence_id`, uid item
daftar tugas), sebuah ritual (perangkatnya: kejadian saat ini), atau
seseorang (semua yang jatuh tempo sekarang).

## Pertanyaan

**Apakah ini diffuser parfum Rituals?** Bukan. Itu adalah integrasi
*Rituals Perfume Genie* (`rituals_perfume_genie`); keduanya dapat dipasang
berdampingan.

**Bagaimana dengan riwayat saya?** Kejadian disimpan satu tahun secara
bawaan (*Simpan riwayat kejadian* di opsi); sesi latihan akan selalu
disimpan.
