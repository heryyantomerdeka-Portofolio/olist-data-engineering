# Laporan Hasil Bisnis dan Evaluasi Data — Olist

**Tanggal analisis:** 19 Desember 2026  
**Sumber analisis:** `fact_order_items`, `dim_products`, `dim_sellers` pada Gold  
**Status pipeline:** Berhasil dijalankan melalui Airflow  
**Status Gold Data Quality:** PASS

---

## 1. Ringkasan Eksekutif

Analisis bisnis dilakukan setelah pipeline Bronze–Silver–Gold berhasil dijalankan. Metrik dihitung langsung dari tabel Gold, terutama `fact_order_items`, dengan penggabungan ke dimensi produk dan seller untuk analisis kategori dan seller.

| KPI | Hasil aktual |
|---|---:|
| Total penjualan item (`SUM(price)`) | **R$ 13.591.643,70** |
| Total ongkos kirim (`SUM(freight_value)`) | R$ 2.251.909,54 |
| Penjualan item + ongkos kirim | **R$ 15.843.553,24** |
| Order unik pada fact | 98.666 |
| Baris item transaksi | 112.650 |
| Average Order Value (AOV), tidak termasuk ongkir | **R$ 137,75** |
| Rata-rata item per order | 1,14 |
| Order terkirim | 96.476 |
| Order terlambat | 7.827 |
| Tingkat keterlambatan dari order terkirim | **8,11%** |
| Rata-rata waktu pengiriman | 12,56 hari |
| Rata-rata keterlambatan pada order terlambat | 9,55 hari |

**Temuan utama:**

1. Nilai penjualan item tercatat sebesar R$ 13,59 juta. Jika ongkos kirim ikut dihitung, total nilai item dan ongkir mencapai R$ 15,84 juta.
2. AOV sebesar R$ 137,75 dihitung dari penjualan item dibagi 98.666 order unik yang terdapat pada tabel fakta.
3. Dari 96.476 order yang terkirim, 7.827 terlambat. Tingkat keterlambatan adalah 8,11%.
4. Kategori dengan item revenue terbesar pada hasil Top 10 adalah `health_beauty`, sebesar R$ 1.258.681,34.
5. Seller dengan item revenue terbesar pada hasil Top 10 adalah seller `4869f7a5dfa277a7dca6462dcf3b52b2`, sebesar R$ 229.472,63.

> **Definisi:** Item revenue adalah jumlah `price` dan tidak termasuk ongkos kirim. Total item revenue + freight adalah penjumlahan `price` dan `freight_value`. Nilai ini bukan laba karena biaya produk, biaya operasional, retur, dan komponen lain belum dikurangkan.

## 2. Ringkasan pipeline dan data

| Lapisan | Implementasi | Hasil |
|---|---|---|
| Bronze | PostgreSQL | 9 tabel, 1.550.922 baris |
| Silver | PySpark / Parquet | 9 tabel hasil transformasi |
| Gold | Pandas / Parquet | 10 tabel: 5 tabel analitik dan 5 tabel Star Schema |
| Orkestrasi | Apache Airflow | DAG berhasil dijalankan |
| Data Quality | Python / Pandas | `Overall Status: PASS` |
| Business Metrics | Python / Pandas | KPI, tren bulanan, Top kategori, seller, dan produk dihitung |

Gold terdiri dari:
- Agregasi: `gold_sales`, `gold_products`, `gold_sellers`, `gold_customers`, `gold_customer_segmentation`.
- Star Schema: `fact_order_items`, `dim_customers`, `dim_products`, `dim_sellers`, `dim_date`.

**Batasan implementasi:** output Gold disimpan sebagai Parquet. DAG Airflow saat ini dijalankan manual (`schedule=None`), belum terjadwal otomatis harian. Dashboard belum dibuat.

## 3. Penjualan dan nilai transaksi

### 3.1 Komponen nilai

| Komponen | Nilai |
|---|---:|
| Item revenue | R$ 13.591.643,70 |
| Freight value | R$ 2.251.909,54 |
| Total termasuk freight | R$ 15.843.553,24 |

Ongkos kirim setara sekitar **16,57% dari item revenue**. Rasio ini menunjukkan besarnya ongkos kirim relatif terhadap nilai barang, bukan margin atau biaya yang ditanggung seller.

### 3.2 AOV dan jumlah item

Rumus AOV:

\[
AOV = \frac{\sum price}{jumlah\ order\ unik}
\]

\[
AOV = \frac{R\$\,13.591.643,70}{98.666}
\approx R\$\,137,75
\]

Rata-rata item per order:

\[
\frac{112.650\ item}{98.666\ order}
\approx 1,14\ item/order
\]

Interpretasi: setiap order pada fact memiliki rata-rata sekitar 1,14 baris item. Angka rata-rata tidak berarti setiap order berisi pecahan item; sebagian order berisi satu item dan sebagian lainnya lebih dari satu.

### 3.3 Catatan rekonsiliasi jumlah order

Tabel Bronze `orders` sebelumnya tercatat memiliki 99.441 baris, sedangkan `fact_order_items` mencakup 98.666 order unik. Ada selisih **775 order** atau sekitar **0,78%** dari jumlah baris `orders`.

Selisih ini belum boleh langsung dianggap sebagai error atau order tanpa item. Perlu rekonsiliasi lebih lanjut antara `orders` Silver dan `fact_order_items` untuk memastikan apakah penyebabnya order yang tidak memiliki item, filter transformasi, atau perbedaan cakupan data.

## 4. Analisis keterlambatan pengiriman

### 4.1 Hasil aktual

| Indikator | Hasil |
|---|---:|
| Order terkirim | 96.476 |
| Order terlambat | 7.827 |
| Order terkirim yang tidak terlambat | 88.649 |
| Late delivery rate | **8,11%** |
| Rata-rata waktu pengiriman | 12,56 hari |
| Rata-rata keterlambatan pada order terlambat | 9,55 hari |

Rumus tingkat keterlambatan:

\[
Late\ Delivery\ Rate =
\frac{Order\ terlambat}{Order\ terkirim}\times 100\%
\]

\[
=\frac{7.827}{96.476}\times 100\%
\approx 8,11\%
\]

**Interpretasi:** sekitar 8 dari setiap 100 order yang terkirim mengalami keterlambatan menurut definisi pada pipeline. Rata-rata keterlambatan 9,55 hari hanya dihitung pada order yang terlambat, bukan pada seluruh order.

### 4.2 Definisi keterlambatan

\[
delivery\_delay\_days =
actual\_delivery\_date - estimated\_delivery\_date
\]

- Hasil negatif: lebih cepat dari estimasi.
- Hasil nol: tepat sesuai estimasi.
- Hasil positif: terlambat.

Flag `is_late_delivery` bernilai benar jika order telah terkirim dan `delivery_delay_days > 0`.

**Catatan:** analisis ini memakai order yang telah terkirim sebagai denominator. Order yang belum terkirim tidak dimasukkan ke perhitungan late delivery rate.

## 5. Kategori dengan item revenue terbesar

### Top 10 kategori

| Peringkat | Kategori | Item revenue | Baris item | Order unik |
|---:|---|---:|---:|---:|
| 1 | health_beauty | R$ 1.258.681,34 | 9.670 | 8.836 |
| 2 | watches_gifts | R$ 1.205.005,68 | 5.991 | 5.624 |
| 3 | bed_bath_table | R$ 1.036.988,68 | 11.115 | 9.417 |
| 4 | sports_leisure | R$ 988.048,97 | 8.641 | 7.720 |
| 5 | computers_accessories | R$ 911.954,32 | 7.827 | 6.689 |
| 6 | furniture_decor | R$ 729.762,49 | 8.334 | 6.449 |
| 7 | cool_stuff | R$ 635.290,85 | 3.796 | 3.632 |
| 8 | housewares | R$ 632.248,66 | 6.964 | 5.884 |
| 9 | auto | R$ 592.720,11 | 4.235 | 3.897 |
| 10 | garden_tools | R$ 485.256,46 | 4.347 | 3.518 |

Sepuluh kategori tersebut menghasilkan total item revenue R$ 8.475.957,56 atau sekitar **62,36%** dari seluruh item revenue.

Kategori `health_beauty` berada di peringkat pertama pada hasil ini. `bed_bath_table` memiliki jumlah baris item terbanyak di antara Top 10, tetapi bukan revenue terbesar. Ini menunjukkan bahwa jumlah item dan nilai penjualan adalah dua ukuran yang berbeda.

### Grafik Top 10 kategori

```mermaid
xychart-beta
    title "Top 10 Kategori berdasarkan Item Revenue (R$ juta)"
    x-axis ["Health", "Watches", "BedBath", "Sports", "Computers", "Furniture", "Cool", "Housewares", "Auto", "Garden"]
    y-axis "R$ juta" 0 --> 1.4
    bar [1.259, 1.205, 1.037, 0.988, 0.912, 0.730, 0.635, 0.632, 0.593, 0.485]
```

## 6. Seller dengan item revenue terbesar

### Top 10 seller

| Peringkat | Seller ID | Kota | Negara bagian | Item revenue |
|---:|---|---|---|---:|
| 1 | 4869f7a5dfa277a7dca6462dcf3b52b2 | guariba | SP | R$ 229.472,63 |
| 2 | 53243585a1d6dc2643021fd1853d8905 | lauro de freitas | BA | R$ 222.776,05 |
| 3 | 4a3ca9315b744ce9f8e9374361493884 | ibitinga | SP | R$ 200.472,92 |
| 4 | fa1c13f2614d7b5c4749cbc52fecda94 | sumare | SP | R$ 194.042,03 |
| 5 | 7c67e1448b00f6e969d365cea6b010ab | itaquaquecetuba | SP | R$ 187.923,89 |
| 6 | 7e93a43ef30c4f03f38b393420bc753a | barueri | SP | R$ 176.431,87 |
| 7 | da8622b14eb17ae2831f4ac5b9dab84a | piracicaba | SP | R$ 160.236,57 |
| 8 | 7a67c85e85bb2ce8582c35f2203ad736 | sao paulo | SP | R$ 141.745,53 |
| 9 | 1025f0e2d44d7041d6cf58b6550e0bfa | sao paulo | SP | R$ 138.968,55 |
| 10 | 955fee9216a65b617aa5c0531780ce60 | sao paulo | SP | R$ 135.171,70 |

Top 10 seller memiliki gabungan item revenue R$ 1.787.241,74 atau sekitar **13,15%** dari total item revenue.

**Cara menilai:** ranking ini menunjukkan seller dengan nilai penjualan barang terbesar. Ini belum cukup untuk menyebut seller sebagai seller dengan performa terbaik secara menyeluruh. Penilaian performa perlu mempertimbangkan jumlah order, tingkat keterlambatan, pembatalan, review pelanggan, dan margin.

## 7. Produk dengan item revenue terbesar

### Top 10 product_id

| Peringkat | Product ID | Item revenue | Baris item | Order unik |
|---:|---|---:|---:|---:|
| 1 | bb50f2e236e5eea0100680137654686c | R$ 63.885,00 | 195 | 187 |
| 2 | 6cdd53843498f92890544667809f1595 | R$ 54.730,20 | 156 | 151 |
| 3 | d6160fb7873f184099d9bc95e30376af | R$ 48.899,34 | 35 | 35 |
| 4 | d1c427060a0f73f6b889a5c7c61f2ac4 | R$ 47.214,51 | 343 | 323 |
| 5 | 99a4788cb24856965c36a24e339b6058 | R$ 43.025,56 | 488 | 467 |
| 6 | 3dd2a17168ec895c781a9191c1e95ad7 | R$ 41.082,60 | 274 | 255 |
| 7 | 25c38557cf793876c5abdd5931f922db | R$ 38.907,32 | 38 | 38 |
| 8 | 5f504b3a1c75b73d6151be81eb05bdc9 | R$ 37.733,90 | 63 | 63 |
| 9 | 53b36df67ebb7c41585e8d54d6772e08 | R$ 37.683,42 | 323 | 306 |
| 10 | aca2eb7d00ea1a7b8ebd4e68314663af | R$ 37.608,90 | 527 | 431 |

Hasil ini menggunakan `product_id` karena tabel dimensi produk yang dipakai dalam script belum menyediakan nama produk. Untuk dashboard yang lebih mudah dibaca, product ID dapat diperkaya dengan nama produk dari sumber yang sesuai.

## 8. Tren penjualan bulanan — cuplikan output

Berikut 10 baris pertama dari output `monthly_sales.csv`, bukan keseluruhan periode.

| Bulan | Item revenue | Freight | Baris item | Order unik |
|---|---:|---:|---:|---:|
| 2016-09 | R$ 267,36 | R$ 87,39 | 6 | 3 |
| 2016-10 | R$ 49.507,66 | R$ 7.301,18 | 363 | 308 |
| 2016-12 | R$ 10,90 | R$ 8,72 | 1 | 1 |
| 2017-01 | R$ 120.312,87 | R$ 16.875,62 | 955 | 789 |
| 2017-02 | R$ 247.303,02 | R$ 38.977,60 | 1.951 | 1.733 |
| 2017-03 | R$ 374.344,30 | R$ 57.704,29 | 3.000 | 2.641 |
| 2017-04 | R$ 359.927,23 | R$ 52.495,01 | 2.684 | 2.391 |
| 2017-05 | R$ 506.071,14 | R$ 80.119,81 | 4.136 | 3.660 |
| 2017-06 | R$ 433.038,60 | R$ 69.924,44 | 3.583 | 3.217 |
| 2017-07 | R$ 498.031,48 | R$ 86.940,14 | 4.519 | 3.969 |

### Grafik cuplikan penjualan bulanan

```mermaid
xychart-beta
    title "Cuplikan Item Revenue Bulanan (R$ ribu)"
    x-axis ["Sep16", "Oct16", "Dec16", "Jan17", "Feb17", "Mar17", "Apr17", "May17", "Jun17", "Jul17"]
    y-axis "R$ ribu" 0 --> 550
    line [0.267, 49.508, 0.011, 120.313, 247.303, 374.344, 359.927, 506.071, 433.039, 498.031]
```

**Peringatan interpretasi:** grafik ini hanya cuplikan 10 baris pertama yang ditampilkan oleh terminal. Bulan yang tidak muncul pada cuplikan tidak boleh dianggap memiliki penjualan nol. Untuk analisis tren lengkap, gunakan seluruh isi `monthly_sales.csv`, periksa bulan yang hilang, dan pastikan cakupan tanggalnya.

Pada cuplikan tersebut, Mei 2017 memiliki item revenue tertinggi di antara 10 bulan yang ditampilkan, yaitu R$ 506.071,14. Ini bukan klaim bahwa Mei 2017 merupakan bulan dengan penjualan tertinggi sepanjang seluruh dataset.

## 9. Hasil Data Quality yang relevan

Validasi Gold menghasilkan `Overall Status: PASS`.

| Pengujian | Hasil | Makna |
|---|---|---|
| Keberadaan 10 tabel Gold | PASS | Semua file dapat ditemukan |
| Tabel tidak kosong | PASS | Semua tabel memiliki baris dan kolom |
| Primary Key dim_customers | PASS | Key tidak NULL dan tidak duplikat |
| Primary Key dim_products | PASS | Key tidak NULL dan tidak duplikat |
| Primary Key dim_sellers | PASS | Key tidak NULL dan tidak duplikat |
| Primary Key dim_date | PASS | Key tidak NULL dan tidak duplikat |
| Primary Key fact_order_items | PASS | Kombinasi order_id + order_item_id unik |
| Foreign Key customer_id | PASS | Key non-NULL yang diuji ditemukan di dimensi |
| Foreign Key product_id | PASS | Key non-NULL yang diuji ditemukan di dimensi |
| Foreign Key seller_id | PASS | Key non-NULL yang diuji ditemukan di dimensi |
| Foreign Key purchase_date_key | PASS | Key non-NULL yang diuji ditemukan pada date_key |
| Nilai price negatif | PASS | Tidak ditemukan |
| Nilai freight_value negatif | PASS | Tidak ditemukan |
| Konsistensi is_late_delivery | PASS | Flag sesuai logika yang diuji |

### Batasan pengujian

- Pemeriksaan foreign key membandingkan nilai non-NULL; belum membuktikan seluruh foreign key bebas NULL.
- Pemeriksaan nilai moneter mendeteksi nilai negatif, tetapi belum menguji seluruh anomali harga.
- Pemeriksaan delivery flag memeriksa konsistensi logika, bukan seluruh aturan bisnis tanggal.
- Belum dilakukan rekonsiliasi menyeluruh seluruh metrik dari sumber Silver terhadap Gold.
- Status PASS hanya berlaku untuk aturan yang benar-benar ada di script validasi.

## 10. Rekomendasi pengujian lanjutan

Prioritas pengembangan berikutnya:

1. **Rekonsiliasi 775 order:** cari order pada tabel `orders` yang tidak muncul pada `fact_order_items`; identifikasi penyebabnya.
2. **NULL pada foreign key:** hitung NULL untuk `customer_id`, `product_id`, `seller_id`, dan `purchase_date_key` pada fact.
3. **Rekonsiliasi revenue:** hitung ulang `SUM(price)` dan `SUM(freight_value)` dari Silver `order_items`, lalu bandingkan dengan Gold fact.
4. **Rekonsiliasi order:** bandingkan jumlah order unik dan item dari sumber dengan hasil Gold.
5. **Validasi tanggal:** periksa tanggal aktual, estimasi, dan tanggal pembelian, termasuk nilai yang tidak logis.
6. **Analisis keterlambatan:** pecah late delivery rate menurut bulan, seller, kategori, dan wilayah.
7. **Dashboard:** buat visualisasi KPI, tren penjualan, kategori, seller, produk, dan pengiriman.
8. **Otomatisasi:** setelah pipeline aman untuk eksekusi berulang, aktifkan jadwal harian Airflow dan notifikasi kegagalan.

## 11. Kesimpulan

Pipeline Olist berhasil memproses 9 tabel sumber melalui Bronze, Silver, dan Gold, membentuk 10 tabel Gold, serta menjalankan validasi kualitas data dengan status PASS.

Analisis bisnis dari Gold menghasilkan:
- Item revenue sebesar **R$ 13,59 juta**.
- Nilai item ditambah ongkir sebesar **R$ 15,84 juta**.
- AOV sebesar **R$ 137,75**.
- Late delivery rate sebesar **8,11%** dari order yang terkirim.
- Kategori dengan item revenue terbesar pada Top 10 adalah `health_beauty`.
- Seller dengan item revenue terbesar pada Top 10 memiliki revenue R$ 229.472,63.

Hasil ini menunjukkan pipeline sudah dapat menghasilkan metrik analitik yang relevan. Sebelum menarik kesimpulan bisnis yang lebih luas, lakukan rekonsiliasi jumlah order dan revenue, lengkapi pemeriksaan NULL, lalu analisis tren bulanan dari keseluruhan file.

**Pernyataan portofolio yang akurat:** membangun pipeline data e-commerce Olist menggunakan PostgreSQL, PySpark, Pandas, Parquet, Star Schema, dan Apache Airflow; menghasilkan 10 tabel Gold, melakukan validasi primary key, foreign key, nilai moneter, dan indikator keterlambatan, serta menghitung KPI penjualan dan pengiriman dari data hasil transformasi.
