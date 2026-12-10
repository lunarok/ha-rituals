Rituals **0.13.0**: **stok konsumsi**. Tidak ada yang berubah pada sebuah konsumsi sampai stoknya diaktifkan.

### Baru
1. **Stok sebuah konsumsi.** Di detail ritual: *Stok per konsumsi* (1 kapsul, 2 tetes, 0,5…), satuan opsional, dan *Peringatan stok* (bawaan 7 hari). Kosongkan *Stok per konsumsi* agar stok tidak dipantau.
2. **Isi ulang** dari panel (dialog ritual, *Stok*: *Tambah* kotak baru atau *Tetapkan ke* setelah dihitung) atau dengan aksi baru `rituals.restock`.
3. **Penghitungan otomatis.** Setiap konsumsi yang ditandai selesai memakai stok, dan membatalkannya mengembalikannya (juga untuk *N kali sehari*).
4. **Sisa hari menurut ritme yang direncanakan**, dan **peringatan stok rendah**:
   - di baris ritual, di panel dan di notifikasi;
   - dengan event `rituals_stock_low`, dipicu sekali, untuk otomasi Anda sendiri.
5. **Sensor *Stok*** per ritual: jumlahnya, dengan atribut `days_left`, `low`, dan `since`.

### Perubahan
- Ekspor JSON dan diagnostik menyertakan stok.
- Panduan: bagian baru *Stok konsumsi*.

### Persyaratan
- Home Assistant **2026.3** atau lebih baru.
