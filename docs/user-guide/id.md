# Rituals: panduan pengguna

> **Status:** versi 1.1 (stabil). Panduan ini diperbarui di setiap rilis.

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

1. nama, jenis, ritme, profil pengingat, *Pantau penyelesaian*, dan *Asisten suara dan agen AI*;
2. jadwal: waktu, hari, atau jumlah kali, sesuai ritme;
3. detail: dosis dan petunjuk untuk asupan, durasi dan tautan (audio
   terpandu, video) untuk aktivitas.

Setiap ritual adalah perangkat dengan entitasnya sendiri. *Ubah ritual*
mengubahnya kapan saja.

### Petunjuk dalam Markdown

Petunjuk sebuah ritual, dan petunjuk latihan dalam program, mendukung
**Markdown**: tampil terformat di panel, kartu, dan sesi terpandu, serta
sebagai teks biasa di kalender (yang juga dibaca Assist).

- paragraf dan baris baru tunggal;
- `**tebal**` dan `*miring*`;
- daftar `- item` dan `1. item`;
- tautan `[teks](https://…)`;
- judul `### Judul`;
- kutipan `> Hati-hati…` untuk peringatan.

Gambar dan HTML mentah tidak didukung.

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

Ritual dimulai saat dibuat: kejadian sebelum saat itu tidak ada, jadi tidak
ada yang lebih awal di hari itu yang ditampilkan atau terlewat. Ritual
*N kali seminggu* yang dibuat di tengah minggu mendapat target proporsional
minggu itu (3 per minggu dibuat hari Kamis: 2). Menjeda ritual dengan sakelar
*Aktif* bekerja dengan cara yang sama: masa jeda tidak pernah terlewat.

Sebagai ganti waktu tetap (atau tambahan), *Setiap hari* dan *Beberapa hari
dalam seminggu* dapat mengikuti **entitas jangkar** yang berisi stempel waktu
(sensor stempel waktu, atau `sun.sun` dengan atribut `next_rising`), dengan
selisih dalam menit. Waktunya mengikuti jam entitas; waktu cadangan dipakai
bila entitas tidak punya.

*N kali seminggu* dapat **mendesak saat minggu mulai sempit**: begitu sisa
hari setelah hari ini tidak lebih banyak dari sisa kali (1 dari 3 pada hari
Jumat), pengingat hari itu memakai profil *Mendesak*, dan panel menunjukkan
berapa yang tersisa.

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

Dengan pemantauan *mati* dan profil *Tidak ada*, ritual hanyalah sebuah
**penanda**: tampil di kalender dan, samar, di panel, tetapi tidak pernah
dinotifikasi, tidak pernah ada di daftar tugas, dan tidak pernah dihitung.

## Stok konsumsi

Sebuah konsumsi dapat memantau **stok**-nya: di detail ritual, isi *Stok per
konsumsi* (1 kapsul, 2 tetes, 0,5 untuk setengah tablet…), opsional satuannya
dan *Peringatan stok* (bawaan 7 hari). Kosongkan *Stok per konsumsi* agar
stok tidak dipantau.

- Isi stok sekali di panel (dialog ritual, *Stok*: *Tambah* kotak baru atau
  *Tetapkan ke* setelah dihitung) atau dengan `rituals.restock`.
- Setiap konsumsi yang ditandai selesai memakai *Stok per konsumsi*;
  membatalkannya mengembalikannya. Selama stok belum diisi, tidak ada yang
  dikurangi.
- Sisa hari mengikuti ritme (dua konsumsi per hari habis dua kali lebih
  cepat). Saat mencapai batas peringatan, baris ritual menandainya di panel
  dan di notifikasi, dan event `rituals_stock_low` dipicu sekali, untuk
  otomasi Anda sendiri (daftar belanja, pesan…).
- Sensor *Stok* ritual memberi jumlahnya, dengan atribut `days_left` dan
  `low`.

## Notifikasi

Rituals menyimpan **paling banyak satu notifikasi** per orang di ponsel.
Saat ada yang jatuh tempo, notifikasi mencantumkan semua yang jatuh tempo
sekarang, termasuk yang jatuh tempo dalam **jendela pengelompokan** (bawaan
5 menit) dan yang sedang diingatkan ulang. Setiap pengingat baru
**menggantikan** notifikasi alih-alih menambah yang baru. Mencentang item,
dari mana pun, memperbaruinya **tanpa suara**, atau menghapusnya jika tidak
ada yang tersisa.

Item yang tidak dijawab setelah pengingatnya sendiri (dan tindak
lanjutnya) ditampilkan sekali lagi bersama pengingat ritual berikutnya,
dengan jamnya (*sejak 08:00*), lalu keluar dari notifikasi: pengingat
tidak lagi menumpuk sepanjang hari. Item tetap terbuka di panel dan daftar
tugas sampai akhir hari, lalu dihitung terlewat.

### Tombol

Judul menampilkan jam pengingat yang memicunya. Baris mengikuti urutan
ini: yang jatuh tempo sekarang, lalu pengingat ulang *(pengingat ulang)*, lalu
kuota *(1/3 minggu ini)*. Item yang tertunda sejak tadi tetap memakai jamnya
sendiri *(sejak 12:00)*. Ritual *N kali per minggu* atau *N kali per hari*
hanya muncul pada pengingatnya sendiri, tidak pernah ikut terbawa pengingat
ritual lain. Penanda tidak pernah muncul.

- Satu item: *Selesai*, *Tunda*, *Lewati*.
- Beberapa item, semuanya jatuh tempo sekarang: *Semua selesai*, *Tunda*,
  *Buka*.
- Dua item yang tidak keduanya jatuh tempo sekarang (terlambat atau kuota):
  satu tombol *✓ nama* per item, dan *Buka*.
- Lebih banyak item: *✓ nama* (atau *✓ N*) hanya mencentang yang jatuh
  tempo sekarang, *Tunda*, *Buka*. Item terlambat dan kuota dicentang dari
  panel.

Android menampilkan paling banyak tiga tombol. Setelah *Semua selesai* atau
*Tunda*, notifikasi diperbarui tanpa suara dan tidak kembali bersama item
lainnya. Durasi penundaan diatur di opsi orang tersebut (bawaan 30 menit).
*Buka* membuka **panel Ritual**, langsung ke ritualnya bila notifikasi hanya
menampilkan satu (sesi latihan terbuka dalam mode terpandu).

### Jam tenang dan privasi

Pengingat yang jatuh pada **jam tenang** ditunda hingga akhir jam tenang,
digabung dalam satu notifikasi. *Sembunyikan detail di layar kunci* membuat
notifikasi menjadi privat di Android: isinya tampil setelah ponsel dibuka.

## Sesi latihan

### Program

Ritual berjenis *sesi latihan* mengikuti sebuah **program**: dokumen JSON
berisi blok (tunggal, superset, sirkuit) latihan. Setiap latihan memiliki
jumlah set, rentang repetisi, dan beban. Impor dengan `rituals.import_program`
(target: perangkat ritual); impor ulang akan menggantinya dan menyimpan
riwayat latihan yang masih ada.

```json
{"name": "Full body A", "rest_seconds": 90, "blocks": [
  {"id": "A", "type": "superset", "exercises": [
    {"id": "squat", "name": "Squat", "sets": 4, "reps": {"min": 8, "max": 15},
     "load": {"type": "weight", "unit": "kg", "step": 2.5, "start": 20}}]}]}
```

| Jenis beban | Pengaturan | Kenaikan |
|---|---|---|
| `weight` | satuan (kg atau lb), langkah, awal | + langkah |
| `level` | daftar tingkat berurutan, awal | tingkat berikutnya |
| `bodyweight` | tidak ada | hanya repetisi |
| `time` | langkah dalam detik, awal | + langkah (repetisi berupa detik) |

Opsional: `rest_seconds` pada blok atau latihan (milik latihan didahulukan,
lalu blok, lalu program; dalam superset atau sirkuit, istirahat datang
setelah latihan terakhir dalam satu putaran), dan `"per_side": true` untuk
latihan satu sisi: mode terpandu meminta kiri dan kanan, dan progresi
mengikuti sisi yang lebih lemah. Repetisi tetap (`"reps": {"min": 12,
"max": 12}`) diterima.

### Variasi yang lebih sulit

Beban `level` dapat naik ke **variasi yang lebih sulit** dari latihan
(push-up dengan lutut, lalu push-up). Tingkat kemudian berupa objek dengan
`reps`, `instructions`, dan `media` sendiri; masing-masing opsional dan
menggantikan milik latihan selama tingkat itu menjadi beban saat ini. Nama
biasa dan variasi bisa dicampur, jadi program yang ada tetap berlaku.

```json
{"id": "pushups", "name": "Push-ups", "sets": 3, "reps": {"min": 8, "max": 15},
 "load": {"type": "level", "levels": [
   "Knee push-ups",
   {"name": "Push-ups", "reps": {"min": 5, "max": 10},
    "instructions": "Body straight, chest to the floor."}]}}
```

Progresi mengikuti rentang repetisi tingkat saat ini, dan usulan meminta
memulai tingkat berikutnya dari minimumnya sendiri (di sini 5). Mode
terpandu menampilkan repetisi, instruksi, dan media tingkat saat ini. Di
editor, tombol di samping tingkat membuka detailnya; kosongkan kolom untuk
memakai milik latihan.

### Catatan

Dua teks Markdown opsional: `notes` pada program (aturan umum,
ditampilkan di layar pembuka sesi terpandu dan di tab Sesi) dan `note`
pada blok (ditampilkan di atas latihan pertama blok). Editor punya kolom
untuk masing-masing.

```json
{"name": "Full body A", "notes": "Buang napas saat mengerahkan tenaga.",
 "blocks": [{"id": "A", "type": "superset",
   "note": "Selingi A1 dan A2, istirahat setelah A2.", "exercises": []}]}
```

### Mengubah program

Di panel, tab **Sesi**, *Program* membuka editor (*Buat program* untuk sesi
yang belum punya program). Editor punya dua tab:

- **Editor**: nama program dan istirahat bawaan, lalu satu kartu per blok
  (pengenal, jenis *tunggal* / *superset* / *sirkuit*, istirahat opsional
  setelah latihan terakhir dalam satu putaran) beserta latihannya. Saat
  terlipat, latihan terbaca seperti `A1 · Squat · 3 × 12–15 · 10 kg`; buka
  untuk mengubah set, repetisi (*Tetap* menyamakan maks dengan min), *per
  sisi*, beban (berat: satuan, langkah, awal; tingkat: daftar yang bisa
  diubah dan tingkat awal; waktu: langkah dalam detik; berat badan),
  progresi, istirahat, petunjuk (*Tulis* / *Pratinjau*) dan media. Panah
  memindahkan blok dan latihan; latihan bisa diduplikasi.
- **JSON**: program sebagai teks, untuk ditempel, diunduh, atau dimuat dari
  berkas. Editor hanya dimuat ulang dari JSON yang valid.

Setiap perubahan diperiksa oleh Home Assistant: kesalahan tampil di bawah
kolomnya dan *Simpan* tetap nonaktif sampai diperbaiki. Sebelum menyimpan,
editor mencantumkan dampak perubahan pada riwayat:

- latihan yang punya riwayat dihapus: riwayat disimpan tetapi tidak
  ditampilkan lagi;
- pengenal baru untuk latihan yang sama: riwayat tidak ikut;
- beban awal diubah padahal latihan sudah punya beban saat ini: beban saat
  ini dipertahankan, kecuali Anda mencentang *Atur beban ke…*;
- tingkat saat ini dihapus dari daftar.

**Pengenal** latihan dibuat dari namanya saat dibuat. Begitu latihan punya
riwayat, pengenal dikunci: riwayat dan beban terikat padanya.

### Mencatat sesi

`rituals.log_session` mencatat repetisi setiap set (dan beban, jika berubah)
lalu menandai sesi selesai; sesi menjadi *sebagian* jika ada set yang kurang.
Setiap latihan memiliki sensor: beban saat ini, sejak kapan, sesi terakhir,
dan apakah kenaikan diusulkan.

### Superset dan sirkuit

Sesi terpandu mengikuti **rencana** yang dihitung Home Assistant: satu
layar per set, dengan satu penghitung (dua untuk `per_side`).

- **Superset** atau **sirkuit** dilakukan **per putaran**: A1 set 1, A2
  set 1, istirahat, A1 set 2, A2 set 2, istirahat… Jumlah putaran blok
  sama dengan latihan yang set-nya paling banyak; latihan dengan set lebih
  sedikit keluar dari putaran terakhir. Blok **single** dilakukan latihan
  demi latihan, semua set berturut-turut.
- **Istirahat** datang setelah latihan terakhir setiap putaran (istirahat
  blok, jika tidak ada istirahat program), juga sebelum blok berikutnya;
  di dalam putaran latihan disambung (*Lanjut: A2 …*) kecuali latihan
  punya istirahat sendiri. Layar istirahat mulai sendiri, memberi tahu
  langkah berikutnya, dan menawarkan *Lewati istirahat* dan *+15 dtk*;
  ponsel bergetar atau berbunyi di akhir jika browser mengizinkan.
- Penghitung **terisi otomatis** dengan set yang sama dari sesi
  sebelumnya, jika tidak dengan set sebelumnya di sesi ini, jika tidak
  dengan batas bawah rentang. Latihan `time` punya pengatur waktu usaha.
- *Sebelumnya* menyimpan nilai yang dimasukkan. *Lewati set ini*
  melewatkan satu set; *Lewati latihan ini* menghapus set yang tersisa.
- **Ringkasan** menampilkan semua set sebelum *Simpan sesi*: nilai bisa
  dikoreksi di sana. Riwayatnya sama seperti latihan demi latihan.
- Layar pembuka menawarkan urutan (*Per putaran* atau *Latihan demi
  latihan*), diingat di perangkat ini. Layar tetap menyala selama sesi;
  menutupnya meminta konfirmasi sebelum set hilang, dan sesi yang belum
  disimpan dapat dilanjutkan dalam satu jam.

### Progresi ganda

Setiap latihan memiliki rentang repetisi [min, max]. Saat **semua set**
mencapai max selama `sessions_at_top` sesi berturut-turut (bawaan 2), Rituals
**mengusulkan** langkah berikutnya (beban + langkah atau tingkat berikutnya)
dan memulai lagi dari min. Usulan tidak pernah diterapkan sendiri: jawab
dengan `rituals.accept_progression`. Usulan yang ditolak akan muncul lagi
setelah jumlah sesi yang sama. `rituals.set_load` mengatur beban secara
manual. Riwayat tidak pernah dihapus.

## Panel dan kartu

### Panel samping

Menu **Ritual** di bilah samping terbuka untuk semua pengguna: masing-masing
melihat orangnya sendiri (orang yang terhubung ke pengguna Home Assistant-nya),
dan administrator dapat berpindah antarorang. Panel ini punya enam tab:

- **Hari ini**: daftar hari ini dengan *Selesai*, *Lewati*, *Tunda* dan
  *Batalkan*. Ketuk ritual untuk detailnya: dosis, instruksi, tautan dan
  pengatur waktu untuk aktivitas yang punya durasi.
- **Besok**: daftar hari berikutnya, hanya baca, untuk melihat apa yang
  akan datang (sesi menampilkan layar pembukanya).
- **Minggu**: kisi ritual × hari dengan status setiap kejadian dan kemajuan
  kuota mingguan; telusuri minggu-minggu sebelumnya.
- **Sesi**: mode terpandu, satu set sekali waktu (*Selesai* pada baris
  sesi juga membukanya). Atur repetisi setiap
  set dengan − / +, mulai pengatur waktu istirahat, lewati latihan, terima
  atau tolak progresi yang diusulkan dan lihat perkembangan beban. *Selesaikan
  sesi* mencatatnya. *Program* membuka editor program.
  Sesi dibuka dengan **layar pembuka**: nama program, catatan, instruksi
  ritual, ringkasan (blok · latihan · ~menit) dan *Mulai*; ⓘ menampilkan
  catatan lagi selama sesi, dan catatan blok muncul di atas latihan
  pertamanya. Setiap kartu sesi menampilkan catatan program (dilipat jika
  panjang) dan tabel beban saat ini dengan sesi di maksimum (↑: progresi
  menunggu).
- **Statistik**: keteraturan minggu demi minggu (keseluruhan, lalu satu
  baris per ritual) dan kurva beban tiap latihan, selama 4 hingga 52 minggu.
  Semua ritual yang dilacak ditampilkan, meski belum ada jadwal; periode
  sebelum ritual dibuat diarsir (*belum dibuat*) dan tidak dihitung.
  *30 hari terakhir* menampilkan satu batang per hari, nilai sensor hari
  di akhir setiap hari.
- **Riwayat**: hari-hari terakhir (7 hingga 365) dan ekspor JSON.

Semuanya diperbarui langsung saat ritual dicentang di tempat lain
(notifikasi, daftar tugas, otomasi).

### Kartu dasbor

Kartu ini menampilkan ritual hari ini beserta tombolnya, dan pintasan ke
panel. Tidak perlu menambahkan sumber daya: cari *Rituals* di pemilih kartu,
atau gunakan YAML:

```yaml
type: custom:rituals-card
title: Rituals          # optional
entry_id: 0123abcd...   # optional: the viewer's own person by default
hide_closed: false      # optional
```

## Entitas

| Entitas | Isi |
|---|---|
| `todo.rituals_<orang>` | daftar hari ini: centang item untuk menandainya selesai |
| `calendar.rituals_<orang>` | kejadian lampau dan mendatang |
| `sensor.rituals_<orang>_today` | persentase penyelesaian hari ini, dengan daftar yang belum dan sudah selesai |
| `sensor.rituals_<orang>_week` | persentase penyelesaian minggu ini, dengan kuota mingguan dan ringkasan per ritual dan per sesi |
| `sensor.rituals_<orang>_last_week` | sama untuk minggu sebelumnya, tetap: berguna untuk ringkasan hari Senin |
| per ritual | jatuh tempo berikutnya, rentetan, sakelar *Aktif* untuk menjedanya |
| per konsumsi dengan stok | sisa stok, sisa hari, rendah |
| per latihan | beban saat ini, sejak kapan, kenaikan yang diusulkan |

## Layanan

| Layanan | Efek |
|---|---|
| `rituals.complete` | menandai selesai |
| `rituals.skip` | melewati |
| `rituals.snooze` | menunda pengingat (menit) |
| `rituals.import_program` | mengimpor program latihan |
| `rituals.log_session` | mencatat sesi |
| `rituals.accept_progression` | menerima atau menolak langkah yang diusulkan |
| `rituals.set_load` | mengatur beban secara manual |
| `rituals.restock` | menambah atau menetapkan stok sebuah konsumsi |
| `rituals.export` | mengekspor riwayat (JSON atau CSV) |

Setiap layanan menargetkan sebuah kejadian (`occurrence_id`, uid item
daftar tugas), sebuah ritual (perangkatnya: kejadian saat ini), atau
seseorang (semua yang jatuh tempo sekarang).

## Assist dan agen AI

Rituals menambahkan lima intent ke Home Assistant:

| Intent | Efek |
|---|---|
| `RitualsComplete` | menandai ritual selesai, berdasarkan namanya |
| `RitualsSkip` | melewatinya |
| `RitualsSnooze` | menunda pengingatnya (menit) |
| `RitualsRestock` | menambah jumlah ke stok sebuah asupan |
| `RitualsStatus` | yang tersisa hari ini atau yang direncanakan besok, kemajuan hari ini, dan tingkat minggu ini; dengan nama, status, rentetan, waktu berikutnya, dan stok ritual itu |

**Agen AI** (agen percakapan OpenAI, Anthropic, Ollama… dengan API
*Assist*, serta server MCP) mendapatkannya sebagai alat begitu daftar tugas
Rituals seseorang dipaparkan di *Pengaturan → Asisten suara → Paparkan*.
Tidak ada lagi yang perlu diatur: "saya sudah minum vitamin D", "apa yang
tersisa hari ini?".

**Agen Assist bawaan** hanya memahami kalimatnya sendiri: salin berkas
contoh bahasa Anda, `custom_sentences/<lang>/rituals.yaml` di folder `docs`
repositori, ke `<config>/custom_sentences/<lang>/` lalu mulai ulang Home
Assistant. Sesuaikan kalimatnya sesuka Anda.

Siapa dan apa yang dapat dijangkau:

- ritual seseorang hanya jika daftar tugasnya dipaparkan ke asisten;
- tanpa nama orang dalam permintaan, orang yang terhubung dengan pengguna
  yang berbicara didahulukan;
- sebuah ritual hanya jika opsi *Asisten suara dan agen AI* aktif (bawaan).
  Matikan untuk ritual yang ingin Anda jauhkan dari agen cloud, misalnya
  obat. Opsi ini hanya mencakup intent Rituals: daftar tugas dan kalender
  mengikuti pengaturan paparan masing-masing;
- pengingat saja (tidak dipantau) dapat ditunda tetapi tidak ditandai;
  penanda tidak pernah dapat dijangkau.

Nama dikenali tanpa memperhatikan huruf besar atau aksen, dan sebagian nama
cukup bila hanya satu ritual yang cocok.

## Pertanyaan

**Apakah ini diffuser parfum Rituals?** Bukan. Itu adalah integrasi
*Rituals Perfume Genie* (`rituals_perfume_genie`); keduanya dapat dipasang
berdampingan.

**Bagaimana dengan riwayat saya?** Kejadian disimpan satu tahun secara
bawaan (*Simpan riwayat kejadian* di opsi); sesi latihan akan selalu
disimpan.

**Bisakah Assist menjawab pertanyaan tentang hari saya?** Bisa: ekspos
`calendar.rituals_<orang>` ke Assist. Setiap acara memuat dosis, instruksi,
dan tautan ritual (serta ringkasan untuk sesi latihan dengan program), lalu
statusnya ("Belum dikerjakan", "Selesai pukul 08:12"…); penanda hanya memuat
instruksinya. Ritual *N kali seminggu* tampil sebagai satu acara per hari
pada waktu pengingatnya: hari-hari saat ritual dikerjakan, lalu hari ini dan
sisa hari selama target belum tercapai.

**Panel atau kartu kosong setelah pembaruan.** Setiap versi menyajikan
berkasnya di alamat baru, dan halaman yang tetap terbuka selama pembaruan
menampilkan *Rituals telah diperbarui* dengan tombol *Muat ulang*. Sumber
dasbor yang ditambahkan manual di `/rituals_static/` tidak lagi berfungsi
(alamat ini dihapus di 0.12.0): sebuah perbaikan di *Pengaturan → Sistem →
Perbaikan* memberitahukannya; hapus sumber tersebut, kartu dimuat otomatis.

**Tidak ada pengingat yang sampai ke ponsel.** Jika layanan notifikasi yang
dipilih untuk seseorang sudah tidak ada (aplikasi pendamping dihapus, ponsel
diganti nama), sebuah perbaikan memberitahukannya: pilih layanan
`notify.mobile_app_…` yang sekarang di opsi orang tersebut.

**Apa yang dilampirkan pada laporan bug?** Diagnostik orang tersebut
(*Pengaturan → Perangkat & layanan → Rituals → ⋮ → Unduh diagnostik*). Nama,
dosis, petunjuk, dan tautan disamarkan.
