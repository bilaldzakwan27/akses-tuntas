# AksesTuntas

Prototipe awal untuk membantu satu fasilitas layanan mencatat hambatan aksesibilitas, penanggung jawab, rencana, dan tindakan petugas. Versi ini menyediakan alur **lapor → penugasan → mulai pekerjaan → catat tindakan → menunggu pemeriksaan**. Ini belum merupakan prototipe final yang menuntaskan seluruh alur pemeriksaan hasil.

## Status pekerjaan

| Bagian | Status v0.1.5 (kandidat; perlu uji integrasi) |
| --- | --- |
| Laporan lokasi dan deskripsi tanpa akun pengunjung | Tersedia |
| Foto hambatan opsional (satu foto) | Implementasi baru; perlu tes integrasi dan browser |
| Kode pelacakan privat dan linimasa kasus | Tersedia |
| Login petugas, pembagian peran, dan antrean sesuai kewenangan | Tersedia; akun demo tetap dan tombol isi otomatis baru |
| Penugasan, rencana, mulai pekerjaan, dan pencatatan tindakan | Tersedia; berakhir di `awaiting_check` |
| Modal penjelasan fitur rencana dan halaman `/rencana/` | Tersedia; hanya informasi, tidak memproses fitur yang direncanakan |
| Sampah laporan dan pemulihan oleh pengelola fasilitas | Tersedia; penghapusan dapat dipulihkan dan tidak menyelesaikan kasus |
| Hasil pemeriksa PASS, FAIL, UNCERTAIN dan penyelesaian terverifikasi | **Belum diimplementasikan; pekerjaan Final Day** |
| Pengaitan kejadian berulang dan riwayat satu hambatan | **Belum diimplementasikan; pekerjaan Final Day** |

Seluruh data bawaan merupakan **data sintetis**. Rencana riset sampai final menggunakan sumber sekunder, simulasi, dan pengujian teknis/internal; tidak mencakup wawancara atau penelitian lapangan. Tidak ada klaim uji pengguna disabilitas, pilot fasilitas, percepatan perbaikan, atau dampak nyata dari aplikasi ini. Hasil tes hanya boleh dilaporkan dari keluaran tes yang benar-benar dijalankan pada versi yang dicatat.

## Menjalankan demo lokal

Instruksi berikut untuk **instalasi baru**. Jika sudah memiliki akun atau laporan pada versi sebelumnya, ikuti [pembaruan v0.1.5](docs/UPDATE_v0.1.5.md): cadangkan database, pertahankan data dan environment lama, lalu jalankan migrasi jika diperlukan dan sinkronkan akun demo saja.

Siapkan Python **3.12 atau lebih baru yang kompatibel dengan Django 5.2**, `pip`, dan dukungan `venv`. Jalankan perintah dari folder yang berisi `manage.py`. Koneksi internet diperlukan saat mengunduh dependensi; demo lokal memakai SQLite secara bawaan.

### Cara cepat

```bash
python scripts/setup_demo.py
```

Pada Linux/macOS, gunakan `python3` bila nama perintah Python adalah `python3`. Pada Windows, `py -3 scripts/setup_demo.py` juga dapat digunakan bila Python Launcher tersedia.

Helper membuat `.venv`, memasang `requirements.txt`, menjalankan migrasi, mengisi data demo, melakukan pemeriksaan konfigurasi, lalu mencetak perintah untuk menyalakan server. **Server tidak otomatis berjalan**; ikuti perintah yang dicetak. Kredensial demo tetap tampil pada halaman login, bukan rahasia produksi.

### Cara manual di Linux/macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py check
python manage.py runserver 127.0.0.1:8000
```

### Cara manual di Windows PowerShell

Perintah berikut menggunakan interpreter virtual environment secara langsung, sehingga tidak memerlukan perubahan kebijakan eksekusi PowerShell.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_demo
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

Jika `py` tidak tersedia, gunakan `python` yang sudah terpasang untuk membuat `.venv`. Aktivasi opsional dilakukan dengan `.\.venv\Scripts\Activate.ps1`; setelah aktif, perintah dapat memakai `python` seperti contoh Linux/macOS.

Buka [http://127.0.0.1:8000/](http://127.0.0.1:8000/). Login staf berada di [http://127.0.0.1:8000/petugas/masuk/](http://127.0.0.1:8000/petugas/masuk/). Hentikan server dengan `Ctrl+C`.

### Akun demo dan kata sandi

`seed_demo` menyiapkan tiga akun simulasi dengan kredensial tetap. Semuanya tampil pada halaman login, dengan tombol **Gunakan akun** yang mengisi formulir; tekan Masuk untuk melanjutkan. Tidak ada alur reset password bagi pengguna demo.

| Username | Password demo |
| --- | --- |
| `demo_pengelola` | `AksesDemo2026!` |
| `demo_petugas` | `AksesDemo2026!` |
| `demo_pemeriksa` | `AksesDemo2026!` |

Kata sandi ini sengaja publik, **khusus localhost dan data sintetis**. Jangan gunakan untuk akun nyata. `seed_demo` menyinkronkan kata sandi tiga akun demo biasa yang sesuai dengan fasilitas dan perannya, tanpa mengubah laporan yang sudah ada atau akun lain. Jika memperbarui instalasi lama, jalankan `python manage.py seed_demo --credentials-only` sekali untuk menyinkronkan akun saja. Akun dengan konflik profil, hak superuser, hak admin, grup, izin khusus, atau akun nonaktif tidak akan ditimpa. Mode `AKSES_DEMO=0` menyembunyikan kredensial dan menolak akses akun demo; jangan deploy database demo sebagai layanan nyata.

## Perbedaan akun dan tugasnya

Semua akun staf memakai halaman login yang sama. Setelah login, nama ruang kerja, username aktif, panduan tugas, dan label aksi menunjukkan peran akun.

| Username demo | Ruang kerja | Hak yang tersedia |
| --- | --- | --- |
| `demo_pengelola` | Kelola laporan fasilitas | Melihat laporan fasilitasnya; menetapkan pelaksana, pemeriksa, dan rencana sebelum penanganan dimulai; memindahkan laporan ke Sampah dan memulihkannya |
| `demo_petugas` | Tugas saya | Melihat laporan yang ditugaskan kepadanya; memulai penanganan lalu mencatat tindakan |
| `demo_pemeriksa` | Antrean pemeriksaan | Membaca kasus yang menunjuknya sebagai pemeriksa; pencatatan PASS/FAIL/UNCERTAIN belum tersedia |

Petugas dan pemeriksa pada data contoh awal ditugaskan pada tiga kasus yang sama, sehingga daftar dan angka ringkasannya dapat sama. Hak melakukan tindakan tetap berbeda. Tombol juga mengikuti tahap kasus: tugas `assigned` dapat dimulai oleh pelaksana; tugas `in_progress` dapat dicatat tindakannya; `awaiting_check` belum mempunyai pencatatan hasil pemeriksaan pada versi ini. Pengelola tetap dapat memindahkan laporan pada tahap tersebut ke Sampah; tindakan administrasi ini tidak menyelesaikan laporan.

Untuk membandingkan peran, klik **Keluar** sebelum masuk memakai akun lain. Tab-tab dalam satu profil browser menggunakan sesi yang sama; gunakan profil browser terpisah atau normal + incognito untuk menjalankan dua peran bersamaan. Cara memperbarui versi lama ada pada [panduan pembaruan v0.1.5](docs/UPDATE_v0.1.5.md).

## Sampah laporan dan pemulihan

Hanya **pengelola fasilitas yang memiliki laporan** dapat menghapus laporan melalui halaman konfirmasi. Alasan sepanjang **3–500 karakter** wajib diisi. Laporan masuk ke **Sampah** dan dapat dipulihkan; tidak ada penghapusan permanen, reset massal, atau penghapusan akun, fasilitas, dan lokasi.

Laporan pada semua tahap dapat dipindahkan ke Sampah. Status penanganannya tidak diubah menjadi selesai. Selama berada di Sampah, laporan tidak muncul dalam antrean dan ringkasan aktif staf, serta tidak dapat diakses melalui pelacakan publik. Pengelola dapat melihat Sampah fasilitasnya dan memulihkan laporan dengan status, penugasan pelaksana/pemeriksa, tindakan, riwayat, dan kode pelacakan yang sama. Saat halaman status diakses untuk laporan yang berada di Sampah, sesi pelacakan sebelumnya dihapus. Setelah pemulihan, pengunjung dapat memasukkan kembali kode privat yang sama untuk membuka pelacakan.

Penghapusan mencatat pelaku, waktu, dan alasan wajib dalam audit privat. Pemulihan mencatat pelaku serta waktu; tidak ada kolom alasan pemulihan terpisah. Alasan penghapusan sebelumnya tetap disimpan dalam `AuditEvent.internal_note` meskipun laporan telah dipulihkan. Audit dan alasan ini tidak ditampilkan kepada pemegang kode pelacakan. Petugas pelaksana, pemeriksa, pengunjung, dan pengelola fasilitas lain tidak berhak menghapus atau memulihkan laporan ini. Sampah merupakan tindakan administrasi; fitur ini tidak menggantikan pemeriksaan hasil.

## Fitur rencana yang tetap ditampilkan

Tautan bertanda **Direncanakan** membuka modal penjelasan, bukan formulir transaksi. Modal dapat ditutup dengan tombol Tutup atau Escape, lalu fokus kembali ke pemicu. Jika modal/JavaScript tidak tersedia, tautan menuju bagian terkait pada halaman GET `/rencana/`.

Lima rencana pengembangan berikutnya: daftar fasilitas, pendaftaran fasilitas, tautan/QR fasilitas, pengelolaan area, dan pelaporan area yang belum tercantum. Dua rencana Final Day tetap pencatatan hasil pemeriksa dan pengaitan kejadian berulang. Penambahan penjelasan antarmuka **tidak berarti tujuh fitur tersebut sudah diimplementasikan**.

Pada formulir laporan, tautan **Tentang area yang belum tercantum** hanya menjelaskan keterbatasan. Dropdown tetap menerima area aktif yang memang terdaftar; tidak ada pilihan lokasi palsu. Membuka modal tidak mengubah area yang dipilih atau deskripsi yang sedang ditulis. Jika area yang tepat belum tersedia, pelaporan area tersebut belum didukung versi ini.

Halaman rencana tidak menerima POST, tidak membuat fasilitas, dan tidak mengubah laporan. Hak akses dan alur kerja yang sudah berjalan tetap berlaku. Panduan tampilan ini dibuat untuk membedakan progres nyata dari rencana pengembangan pada demo.

## Konfigurasi

Konfigurasi opsional dibaca dari `.env` di folder proyek. Variabel lingkungan yang sudah ditetapkan mempunyai prioritas terhadap `.env`. Jangan commit berkas `.env`, basis data demo, atau rahasia lokal.

| Variabel | Penggunaan |
| --- | --- |
| `DB_ENGINE` | `sqlite` secara bawaan; gunakan `postgres` untuk PostgreSQL |
| `AKSES_DEMO` | `1` secara bawaan untuk menandai mode demo; mengubahnya tidak memvalidasi penggunaan nyata |
| `DJANGO_DEBUG` | `1` untuk pengembangan lokal; `0` untuk konfigurasi produksi yang sudah disiapkan |
| `DJANGO_SECRET_KEY` | Rahasia Django; wajib disediakan bila debug dimatikan |
| `DJANGO_ALLOWED_HOSTS` | Nama host dipisahkan koma; bawaan hanya host lokal |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Origin lengkap tepercaya, dipisahkan koma, bila memang diperlukan |
| `DJANGO_LOG_LEVEL` | Tingkat pencatatan; bawaan `WARNING` |

Dalam mode debug, aplikasi dapat membuat rahasia lokal pada `var/secret_key` bila `DJANGO_SECRET_KEY` belum diberikan. Berkas ini bukan untuk dibagikan. Mode produksi memerlukan pengaturan tersendiri; lihat batas operasional di bawah.

### PostgreSQL

Siapkan server PostgreSQL, basis data, dan akun yang dapat mengakses basis data itu. Aplikasi tidak memasang server PostgreSQL atau membuat akun basis data untuk Anda. Isi `.env` dengan nilai lokal yang sesuai:

```dotenv
DB_ENGINE=postgres
POSTGRES_DB=akses_tuntas
POSTGRES_USER=akses_tuntas
POSTGRES_PASSWORD=ganti_dengan_sandi_database_lokal
POSTGRES_HOST=127.0.0.1
POSTGRES_PORT=5432
AKSES_DEMO=1
DJANGO_DEBUG=1
```

Jalankan kembali `python manage.py migrate`, lalu `python manage.py seed_demo`. Berpindah backend tidak menyalin isi SQLite ke PostgreSQL. Pengujian Django pada PostgreSQL juga memerlukan izin untuk membuat basis data pengujian terpisah.

### Docker dan PostgreSQL lokal opsional

`Dockerfile` dan `compose.yaml` menyediakan opsi demo PostgreSQL lokal. Isi `POSTGRES_PASSWORD` dan `DJANGO_SECRET_KEY` pada `.env` dengan rahasia lokal yang kuat, lalu jalankan `docker compose up --build`. Setelah layanan web siap, buka terminal lain pada folder proyek dan jalankan `docker compose exec web python manage.py seed_demo`; gunakan kredensial tetap yang muncul di halaman login. Buka `http://127.0.0.1:8000/`. Konfigurasi ini membatasi port web ke localhost dan memakai HTTP lokal; **jalur Docker/PostgreSQL belum dijalankan atau diverifikasi dalam paket ini**, dan bukan konfigurasi produksi yang sudah siap pakai.

## Pengujian teknis

Dengan virtual environment aktif:

```bash
python manage.py check
python manage.py test
```

Tanpa aktivasi di Windows, gunakan `.\.venv\Scripts\python.exe` menggantikan `python`. Simpan versi/commit, lingkungan, perintah, hasil, dan kegagalan yang ditemukan. Daftar pengujian bukan bukti bahwa pengujian telah lulus. Pengujian otomatis dan pemeriksaan antarmuka internal juga bukan studi pengguna atau bukti perbaikan akses fisik.

Versi yang diuji, hasil aktual, dan batas bukti dicatat dalam [catatan pengujian](docs/TEST_REPORT.md). Petunjuk memulihkan riwayat Git dari paket ada pada [riwayat versi](docs/VERSION_HISTORY.md).

Ikuti [panduan demo](docs/DEMO_GUIDE.md) untuk memeriksa alur manual. Rincian [arsitektur](docs/ARCHITECTURE.md) dan [pekerjaan Final Day](docs/FINAL_DAY_PLAN.md) menjelaskan batas versi ini.

## Batas operasional

Paket ini ditujukan untuk demo lokal dengan data sintetis. `runserver` merupakan server pengembangan, bukan server produksi. Hosting nyata membutuhkan lingkungan Python WSGI/ASGI yang sesuai, HTTPS, konfigurasi host dan origin, rahasia lingkungan, penyimpanan persisten, serta prosedur operasi.

Pengaturan `DJANGO_SECURE_COOKIES` dan `DJANGO_SSL_REDIRECT` secara bawaan mengikuti kebalikan mode debug. `DJANGO_TRUST_PROXY` hanya boleh diaktifkan untuk proxy yang benar-benar tepercaya dan dikonfigurasi sesuai. Pembatasan percobaan berbasis cache memori lokal untuk demo tidak sama dengan pembatasan yang konsisten di seluruh proses/server produksi. Jangan membuka versi ini untuk laporan nyata hanya dengan mematikan label demo.

## Bantuan AI, kontribusi, dan sumber

Prototipe pertama ini dibuat dengan bantuan material **OpenAI ChatGPT**, termasuk penyusunan kode awal, dokumentasi, dan rancangan pengujian. Bantuan AI harus disebutkan dalam proposal serta catatan produk. Anggota terdaftar tetap bertanggung jawab memahami, meninjau, menguji, memperbaiki, dan menjelaskan solusi.

Nama anggota tidak otomatis menjadi atribusi penulis kode hasil generasi. Catat kontribusi individual setelah ditinjau bersama tim dan didukung commit, tugas, atau bukti kerja yang relevan. Reza adalah ketua tim yang sudah disebut dalam proposal; pembagian kerja lain perlu disepakati dan dicatat oleh tim.

Dependensi dan versinya tercatat dalam `requirements.txt`; perhatikan lisensi masing-masing saat mendistribusikan paket. Dokumentasi resmi yang menjadi rujukan:

- [Instalasi Django 5.2](https://docs.djangoproject.com/en/5.2/intro/install/)
- [Autentikasi dan pengelolaan kata sandi](https://docs.djangoproject.com/en/5.2/topics/auth/default/)
- [Menjalankan pengujian Django](https://docs.djangoproject.com/en/5.2/topics/testing/overview/)
- [Persiapan deployment Django](https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/)
- [W3C WAI Forms Tutorial](https://www.w3.org/WAI/tutorials/forms/)


Rujukan perilaku dialog: [HTML Standard — dialog](https://html.spec.whatwg.org/multipage/interactive-elements.html#the-dialog-element).

## Catatan kandidat v0.1.5

Foto opsional, formulir satu halaman, dan kredensial demo tetap pada login ditambahkan dengan bantuan OpenAI ChatGPT. Anggota tim harus meninjau, menjalankan, menguji, memperbaiki, serta mencatat kontribusi nyata sebelum submission. Paket belum diuji integrasi Django pada lingkungan pembuatan ini; lihat docs/TEST_REPORT.md. Tidak ada perubahan terhadap tugas Final Day.
