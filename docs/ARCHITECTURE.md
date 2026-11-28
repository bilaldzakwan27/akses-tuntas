# Arsitektur AksesTuntas v0.1

Dokumen ini menjelaskan prototipe awal satu fasilitas. Django merender halaman HTML dan menerima formulir pengunjung serta petugas. JavaScript hanya membantu interaksi antarmuka; keputusan izin dan perubahan status tetap diperiksa oleh server. Penyimpanan bawaan demo menggunakan SQLite, dengan konfigurasi PostgreSQL tersedia melalui `.env`.

## Model dan tanggung jawab

| Model | Isi utama dan tujuan |
| --- | --- |
| `Facility` | Fasilitas dan penanda data demo |
| `Location` | Lokasi aktif di dalam fasilitas |
| `StaffProfile` | Hubungan akun Django, fasilitas, dan peran `manager`, `worker`, atau `checker` |
| `Case` | Satu laporan: lokasi, deskripsi, jenis hambatan, status, penugasan, rencana, catatan, hash kode privat, versi, dan waktu |
| `ActionRecord` | Tindakan yang dicatat pelaksana dan kendala yang masih ada |
| `AuditEvent` | Peristiwa kasus, aktor, waktu, label, dan catatan yang aman ditampilkan pada linimasa |

`Case` memakai UUID. Referensi singkat berawalan `AT-` berguna untuk menyebut laporan, tetapi **bukan kode akses privat**. Model pemeriksaan hasil dan identitas hambatan yang menghubungkan beberapa kejadian belum tersedia pada v0.1.

## Alur status yang sudah tersedia

| Dari | Ke | Pelaku dan syarat |
| --- | --- | --- |
| Laporan baru | `received` | Pengunjung mengirim lokasi yang valid dan deskripsi |
| `received` atau `assigned` | `assigned` | Pengelola dalam fasilitas yang sama menetapkan pelaksana, pemeriksa, jenis hambatan, dan rencana |
| `assigned` | `in_progress` | Pelaksana yang ditugaskan mulai mengerjakan |
| `in_progress` | `awaiting_check` | Pelaksana yang ditugaskan menyimpan catatan tindakan |

`awaiting_check` adalah batas alur versi ini. Tidak ada state terverifikasi, tombol PASS/FAIL, atau endpoint pencatatan hasil pemeriksa. Pemeriksa yang ditugaskan baru memiliki akses baca yang sesuai kewenangannya. Tindakan yang dicatat tidak membuktikan hambatan telah hilang, dan tidak ada penutupan karena pelapor diam.

Penugasan, mulai pekerjaan, dan pencatatan tindakan membawa nilai `version`. Server menolak formulir lama agar pembaruan tidak diam-diam menggantikan versi kasus yang sudah berubah. Perubahan kasus dan peristiwa audit disimpan melalui layanan backend dalam transaksi. Ini adalah riwayat aplikasi, bukan klaim log yang kebal perubahan oleh administrator basis data.

## Peran dan batas akses

| Peran | Akses v0.1 |
| --- | --- |
| Pengunjung | Membuat laporan dan membaca ringkasan kasus yang dibuka dengan kode privatnya |
| Pengelola | Membaca antrean fasilitasnya, mengklasifikasikan hambatan, menetapkan peran, dan mencatat rencana |
| Pelaksana | Membaca kasus yang ditugaskan kepadanya, mulai bekerja, dan mencatat tindakan |
| Pemeriksa | Membaca kasus yang menunjuknya sebagai pemeriksa; pencatatan hasil masih pekerjaan Final Day |

Server memeriksa peran, fasilitas, hubungan penugasan, state, isi formulir, dan versi sebelum mengubah data. Pembatasan tidak hanya bergantung pada tombol yang terlihat. Formulir POST memakai perlindungan CSRF, termasuk keluar dari sesi staf.

## Kode privat dan informasi yang terlihat

Pengunjung tidak perlu akun. Setelah laporan dibuat, kode acak ditampilkan pada tanda terima. Basis data menyimpan hash kode, bukan nilai aslinya. Kode tidak diletakkan pada URL atau disimpan sebagai rahasia mentah dalam sesi. Saat pelacakan, kode dikirim melalui POST; sesi yang berhasil hanya mempertahankan akses ke kasus yang telah diperiksa.

Siapa pun yang memegang kode dapat melihat ringkasan kasus tersebut. Kode itu bukan verifikasi identitas dan tidak memberikan izin mengubah kasus. Simpan kode dengan hati-hati; versi ini tidak menyediakan pemulihan kode melalui surel atau akun pengunjung.

Ringkasan privat pengunjung mencakup deskripsi laporan, lokasi, status, rencana tindakan, kendala yang disampaikan, waktu, dan peristiwa publik. **Rencana tindakan dan catatan kendala dapat dibaca pemegang kode.** Hindari data rahasia pada kolom atau peristiwa yang tampil di ringkasan. `internal_note` hanya untuk halaman petugas yang berwenang dan tidak dimasukkan ke konteks pelacakan pengunjung.

Formulir satu halaman meminta lokasi dan deskripsi; satu foto bersifat opsional. Foto yang dinormalisasi disimpan dalam tabel ReportPhoto dan diakses melalui endpoint staf yang memeriksa hak akses kasus; tidak disajikan secara publik. Kontak dan informasi disabilitas tidak diwajibkan. Jangan memasukkan data pribadi atau medis ke data demo. Akun simulasi bawaan menggunakan kata sandi tetap yang sengaja ditampilkan pada login dalam mode demo. Akun demo tidak boleh digunakan untuk produksi; AKSES_DEMO=0 menyembunyikan kredensial dan memblokir akses akun demo.

## Keputusan yang masih perlu dikerjakan

- Pemeriksaan hasil: model check, pengamat dan waktu observasi, PASS/FAIL/UNCERTAIN, serta syarat perubahan state.
- Kejadian berulang: identitas hambatan stabil dan tautan antarkasus yang tidak menimpa hasil terdahulu.
- Aturan pemeriksaan fisik dan penanggung jawab operasional pada fasilitas nyata; belum ada mitra atau penelitian lapangan dalam rencana lomba ini.
- Kebutuhan produksi: HTTPS, host Python yang sesuai, pengelolaan rahasia, pemantauan, cadangan, retensi, dan pembatasan percobaan lintas proses.

Cache memori lokal pada demo tidak menyediakan pembatasan percobaan yang terdistribusi. Konfigurasi PostgreSQL juga perlu diuji pada lingkungan tujuan; pilihan backend tidak otomatis membuktikan kesiapan produksi.

Nonce pada formulir melindungi pengiriman ulang secara berurutan, misalnya ketika halaman tanda terima dimuat ulang. Mekanisme sesi ini belum menjamin deduplikasi untuk dua permintaan yang datang bersamaan; hal tersebut memerlukan kunci idempotensi unik pada basis data bila ditambahkan nanti.

## Rujukan implementasi

- [Autentikasi Django](https://docs.djangoproject.com/en/5.2/topics/auth/default/)
- [Transaksi basis data Django](https://docs.djangoproject.com/en/5.2/topics/db/transactions/)
- [Perlindungan CSRF Django](https://docs.djangoproject.com/en/5.2/ref/csrf/)
- [Checklist deployment Django](https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/)

