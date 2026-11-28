# Panduan demo lokal

Gunakan data sintetis dan kredensial tetap yang ditampilkan pada halaman login. Demo ini menunjukkan alur sampai **menunggu pemeriksaan**. Pemeriksaan hasil dan pengaitan kejadian berulang belum tersedia.

## Persiapan

1. Untuk instalasi baru, jalankan setup serta server sesuai README. Untuk instalasi yang sudah mempunyai data, ikuti [pembaruan v0.1.5](UPDATE_v0.1.5.md), termasuk backup database dan migrasi jika diperlukan dan sinkronisasi akun demo saja.
2. Pada halaman login, klik Gunakan akun untuk memilih peran, lalu klik Masuk. Akun tersebut hanya untuk demo lokal.
3. Gunakan dua profil browser terpisah, atau satu jendela normal untuk pengunjung dan satu jendela privat/incognito untuk staf. Dua jendela biasa dalam profil yang sama berbagi sesi; keluar dari akun staf dapat menghapus sesi pelacakan pengunjung.
4. Pakai salah satu lokasi sintetis yang tersedia. Jangan mengganti data demo dengan identitas atau laporan orang nyata.

## Alur yang dapat ditunjukkan

| Langkah | Tindakan | Hal yang diperiksa |
| --- | --- | --- |
| 1 Pengunjung | Buka `/lapor/`, pilih lokasi, tulis `Simulasi: jalur landai terhalang tumpukan kursi.` | Hanya lokasi dan deskripsi yang diperlukan |
| 2 Tanda terima | Simpan kode privat; buka pelacakan dan masukkan kode | Kasus yang benar terlihat tanpa kode di URL |
| 3 Pengelola | Masuk di `/petugas/masuk/`, buka laporan, pilih pelaksana dan pemeriksa, isi klasifikasi dan rencana | Kasus mempunyai penanggung jawab dan rencana; belum ada klaim akses pulih |
| 4 Pelaksana | Keluar dari akun pengelola melalui tombol aplikasi, masuk sebagai petugas yang ditugaskan, lalu mulai pekerjaan | Status menjadi sedang dikerjakan |
| 5 Catat tindakan | Isi `Simulasi: kursi dipindahkan dari jalur; hasil masih perlu diperiksa.` | Status berhenti pada menunggu pemeriksaan |
| 6 Pengunjung | Muat ulang pelacakan pada jendela pengunjung | Tindakan dan status terbaru terlihat; tidak muncul penyelesaian terverifikasi |
| 7 Pemeriksa | Bila diperlukan, masuk sebagai pemeriksa yang ditugaskan | Akses baca tersedia; pencatatan hasil belum diimplementasikan |

Rencana tindakan, catatan kendala yang terlihat, dan peristiwa publik dapat dibaca pemegang kode. Catatan internal petugas tidak boleh muncul pada pelacakan pengunjung. Kode akses privat berbeda dari referensi singkat `AT-...`.

Tabel ini berisi langkah pemeriksaan dan hasil yang diharapkan, **bukan catatan bahwa pengujian telah dijalankan atau lulus**. Bila sesuatu berbeda, catat versi, langkah, hasil aktual, dan kegagalannya sebelum mengubah dokumentasi progres.

## Demo opsional: Sampah dan pemulihan laporan

Gunakan satu laporan sintetis yang dibuat untuk demonstrasi ini. Langkah berikut merupakan **pemeriksaan yang direncanakan**, bukan bukti bahwa semuanya sudah diuji melalui browser.

1. Catat referensi kasus, status saat ini, pelaksana/pemeriksa, dan tindakan yang telah tercatat. Simpan kode privat di jendela pengunjung yang terpisah.
2. Masuk sebagai pengelola fasilitas yang memiliki laporan. Buka tindakan penghapusan dan halaman konfirmasinya. Isi alasan sintetis, misalnya `Simulasi: laporan duplikat untuk demonstrasi Sampah.` Alasan wajib berisi 3–500 karakter.
3. Konfirmasikan pemindahan ke Sampah. Periksa bahwa laporan tidak lagi masuk daftar dan ringkasan aktif; laporan tersedia pada Sampah pengelola. Ini tidak mengubah status menjadi selesai atau terverifikasi.
4. Pada jendela pengunjung, coba pelacakan dengan kode yang sama. Laporan yang berada di Sampah tidak boleh tersedia, dan alasan penghapusan tidak boleh ditampilkan kepada pengunjung. Akses ke halaman status laporan tersebut juga menghapus sesi pelacakan sebelumnya.
5. Melalui Sampah, pengelola memulihkan laporan. Periksa bahwa status sebelumnya, pelaksana/pemeriksa, tindakan, dan riwayat tetap ada; jejak penghapusan/pemulihan juga dipertahankan secara privat. Pemulihan mencatat pelaku dan waktu tanpa meminta alasan terpisah; alasan penghapusan sebelumnya tetap tersimpan dalam audit privat.
6. Masukkan kembali kode privat yang sama melalui formulir pelacakan pada jendela pengunjung; sesi sebelumnya tidak pulih otomatis. Setelah pemulihan, pelacakan harus tersedia kembali tanpa membocorkan alasan atau catatan audit privat.

Laporan pada semua status dapat dipindahkan ke Sampah, termasuk **Menunggu pemeriksaan**. Hanya pengelola fasilitasnya yang berwenang menghapus atau memulihkan; pelaksana, pemeriksa, pengunjung, dan pengelola fasilitas lain tidak mempunyai hak tersebut. Tidak ada penghapusan permanen atau reset massal. Jika hasil berbeda dari harapan, catat temuan; jangan menyebut langkah ini lulus sebelum diperiksa.

Sampah merupakan pengelolaan laporan, sehingga tetap pisahkan demonstrasinya dari klaim pemeriksaan hasil. Untuk video dua menit, utamakan alur inti; bagian Sampah dapat ditampilkan sebagai demonstrasi tambahan.

## Penjelasan progres untuk presentasi

Kalimat berikut dapat dipakai setelah alur pada versi yang direkam benar-benar diperiksa:

> This is a working local prototype of reporting, assignment, and action recording using synthetic data. It stops at Awaiting check. Checker outcomes and recurrence history remain Final Day work. No interviews or field pilots have been conducted, and this demonstration does not establish real accessibility or repair outcomes.

Fitur yang belum ada tetap dapat ditunjukkan lewat tautan **Direncanakan** dan modal penjelasan. Jelaskan bahwa modal tersebut hanya informasi rencana; jangan menyebutnya sebagai direktori, pendaftaran, hasil pemeriksaan, atau recurrence yang sudah berfungsi. Jangan menampilkan tombol PASS/FAIL atau data seolah-olah hasil telah disimpan. Gambar rancangan tetap diberi label **concept / planned feature** yang terlihat jelas.

## Memeriksa pembanding secara adil

Jika tim menjalankan pembandingan internal dengan WhatsApp dan spreadsheet, gunakan kasus, peran, informasi, dan aturan pemeriksaan yang sama. Beri spreadsheet kolom yang memadai. Pisahkan waktu penyiapan dari waktu tugas, dan tukar urutan kondisi bila memungkinkan.

Catat keberhasilan tugas digital, durasi, langkah pencatatan, kesalahan status, dan pemahaman status. Sebut jumlah operator serta hasil mentah. Chat buatan harus disebut simulasi chat. Sampai hasil nyata dicatat, pembandingan tersebut tetap rencana; percobaan oleh tim bukan riset pengguna atau ukuran waktu perbaikan fisik.

## Mendemonstrasikan rencana pengembangan

Setelah memperagakan alur yang sudah berfungsi, buka **Rencana fitur** atau salah satu tautan bertanda **Direncanakan**. Tunjukkan judul, batas versi sekarang, dan tahap yang direncanakan. Tutup modal; tidak ada pengiriman formulir atau perubahan status. Jangan menghabiskan sebagian besar video dua menit untuk menjelajahi placeholder. Alur inti dan batas progres tetap perlu terlihat.

Untuk memeriksa pemulihan fokus, buka modal dengan keyboard, tekan Escape, dan pastikan fokus kembali ke tautan pembuka. Pada formulir laporan, isi area dan deskripsi terlebih dahulu, buka penjelasan area yang belum tercantum, lalu tutup; isian harus tetap ada.
