# Laporan Validasi dan Rekonsiliasi Data Olist

**Tanggal:** 19 Desember 2026  
**Proyek:** Olist Data Platform  
**Cakupan:** Investigasi selisih order, validasi relasi, rekonsiliasi revenue, dan integritas Gold Layer.

---

## 1. Executive Summary

Validasi dilakukan untuk memastikan konsistensi data pada pipeline Bronze, Silver, dan Gold.

Hasil pemeriksaan menunjukkan:

- Terdapat 775 order pada Silver `orders` yang tidak muncul di Gold `fact_order_items`.
- Seluruh 775 order tersebut tidak memiliki item pada Silver `order_items`.
- Tidak ditemukan orphan records antara Silver `orders` dan `order_items`.
- Total `price` dan `freight_value` pada Silver sama persis dengan Gold.
- Seluruh Primary Key dan Foreign Key pada Gold lolos pemeriksaan.
- Tidak ditemukan NULL, duplikasi primary key, atau orphan foreign key.

**Overall validation result: PASS.**

## 2. Investigasi Selisih Order

### 2.1 Perbandingan jumlah order

| Dataset | Jumlah order unik |
|---|---:|
| Silver orders | 99.441 |
| Silver order_items | 98.666 |
| Gold fact_order_items | 98.666 |
| Order tidak muncul di Gold fact | 775 |

### 2.2 Analisis order tanpa item

Dari 775 order yang tidak muncul di Gold fact:

| Kondisi | Jumlah |
|---|---:|
| Memiliki item | 0 |
| Tidak memiliki item | 775 |

Distribusi status:

| Status | Jumlah |
|---|---:|
| unavailable | 603 |
| canceled | 164 |
| created | 5 |
| invoiced | 2 |
| shipped | 1 |
| **Total** | **775** |

### 2.3 Kesimpulan

Seluruh 775 order tidak memiliki pasangan `order_id` pada Silver `order_items`.

Karena `fact_order_items` merupakan fact table pada tingkat item transaksi, order tanpa item tidak menghasilkan baris pada fact tersebut.

Selisih ini dapat dijelaskan oleh struktur data sumber dan bukan merupakan bukti kegagalan transformasi Gold.

## 3. Validasi Relasi Order

Pemeriksaan dilakukan untuk memastikan setiap `order_id` pada Silver `order_items` memiliki pasangan pada Silver `orders`.

| Pemeriksaan | Hasil |
|---|---:|
| Order items tanpa pasangan order | 0 |
| Status | PASS |

Tidak ditemukan orphan order items.

## 4. Revenue Reconciliation

Rekonsiliasi membandingkan agregat transaksi Silver `order_items` dengan Gold `fact_order_items`.

| Metrik | Silver | Gold | Selisih |
|---|---:|---:|---:|
| Total price | R$ 13.591.643,70 | R$ 13.591.643,70 | R$ 0,00 |
| Total freight | R$ 2.251.909,54 | R$ 2.251.909,54 | R$ 0,00 |

### Kesimpulan

- Total `price` konsisten antara Silver dan Gold.
- Total `freight_value` konsisten antara Silver dan Gold.
- Tidak ditemukan perbedaan agregat nilai transaksi.

**Status: PASS.**

## 5. Gold Primary Key Validation

| Tabel | NULL | Duplicate | Status |
|---|---:|---:|---|
| dim_customers | 0 | 0 | PASS |
| dim_products | 0 | 0 | PASS |
| dim_sellers | 0 | 0 | PASS |
| dim_date | 0 | 0 | PASS |
| fact_order_items | 0 | 0 | PASS |

Primary key pada fact menggunakan kombinasi `order_id` dan `order_item_id`.

## 6. Gold Foreign Key Validation

| Foreign Key | NULL | Orphan | Status |
|---|---:|---:|---|
| customer_id | 0 | 0 | PASS |
| product_id | 0 | 0 | PASS |
| seller_id | 0 | 0 | PASS |
| purchase_date_key | 0 | 0 | PASS |

Seluruh foreign key memiliki nilai dan pasangan pada tabel dimensi yang sesuai.

## 7. Rekapitulasi Validasi

| Area | Status |
|---|---|
| Bronze validation | PASS |
| Silver transformation | PASS |
| Gold transformation | PASS |
| Gold data quality | PASS |
| Investigasi selisih order | PASS |
| Relasi orders dan order_items | PASS |
| Revenue reconciliation | PASS |
| Primary key validation | PASS |
| Foreign key validation | PASS |

## 8. Kesimpulan Akhir

Berdasarkan pemeriksaan yang dilakukan, pipeline Olist berhasil mempertahankan konsistensi jumlah order yang memiliki item dan nilai agregat transaksi dari Silver ke Gold.

Seluruh pemeriksaan integritas primary key dan foreign key pada Gold juga berhasil.

Hasil ini memberikan bukti bahwa proses transformasi dan struktur relasi Gold telah memenuhi pemeriksaan kualitas yang dilakukan.

## 9. Rekomendasi Selanjutnya

1. Melakukan pemeriksaan kualitas tambahan pada aturan bisnis transaksi.
2. Melakukan rekonsiliasi nilai transaksi pada tingkat baris apabila dibutuhkan.
3. Menyiapkan publikasi tabel Gold ke Google BigQuery.
4. Membangun dashboard bisnis menggunakan Google Looker Studio.
5. Menyimpan hasil validasi sebagai evidence proyek.

---

**Project:** Olist Data Platform  
**Validation:** Silver to Gold  
**Final Result:** PASS