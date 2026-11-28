# Rencana pekerjaan Final Day

Tanggal dan durasi sesi mengikuti konfirmasi terbaru panitia. Dokumen ini tidak mengunci tanggal yang bertentangan antara sumber acara. Rencana harus diperbarui sebelum sesi agar pekerjaan yang disebut masih benar-benar belum selesai.

## Titik awal v0.1

Alur yang tersedia adalah laporan pengunjung, pelacakan privat, penugasan dan rencana pengelola, mulai pekerjaan, serta catatan tindakan yang berhenti pada `awaiting_check`. Semua contoh memakai data sintetis. **Hasil pemeriksa dan riwayat kejadian berulang belum diimplementasikan.**

Sebelum sesi, rekam commit awal atau identitas versi arsip, daftar fitur yang berfungsi, fitur yang belum selesai, lingkungan menjalankan aplikasi, dan hasil tes yang benar-benar diperoleh. Tetapkan pemilik tugas setelah ditinjau tim; nama anggota tidak diisi sebagai bukti kontribusi hanya karena tercantum dalam proposal.

## Tugas 1 Mengintegrasikan pemeriksaan hasil

Bangun catatan pemeriksaan yang merujuk tindakan, pemeriksa yang ditugaskan, waktu observasi, hasil PASS/FAIL/UNCERTAIN, dan penjelasannya. Tambahkan state serta antarmuka yang membedakan penyelesaian terverifikasi dari kasus yang masih belum terselesaikan.

Kriteria selesai:

- Hanya pemeriksa yang ditugaskan pada kasus dan fasilitas tersebut dapat mencatat hasil.
- PASS dengan catatan lengkap dapat menghasilkan status terverifikasi; tindakan saja tidak cukup.
- FAIL dan UNCERTAIN menjaga kasus belum terselesaikan, dengan alasan yang tercatat.
- Tidak ada pemeriksaan atau tidak ada respons pelapor tidak menyebabkan penutupan.
- Pembaruan kasus, catatan pemeriksaan, dan audit disimpan secara konsisten; permintaan lama atau tanpa izin ditolak.
- Linimasa menampilkan perbedaan tindakan dan hasil pemeriksaan tanpa menyatakan seluruh gedung aksesibel.

Bukti yang disimpan: perubahan kode/migrasi, hasil pengujian cabang PASS/FAIL/UNCERTAIN dan tanpa pemeriksaan, percobaan perubahan tanpa izin, serta rekaman satu alur sintetis dari laporan hingga pemeriksaan. Catat kegagalan dan koreksinya. Daftar ini belum merupakan hasil tes.

## Tugas 2 Menghubungkan kejadian berulang

Tambahkan identitas hambatan yang stabil serta kemampuan pengelola menautkan kejadian baru ke hambatan yang sama. Bangun tampilan riwayat yang menjaga konteks tiap kejadian dan batas akses pengunjung maupun staf.

Kriteria selesai:

- Kejadian baru membuat kasus terbuka yang terpisah; tidak mewarisi status selesai dari kejadian lama.
- Tindakan dan pemeriksaan terdahulu mempertahankan aktor, waktu, dan hasilnya.
- Pengaitan tidak boleh melintasi fasilitas tanpa kewenangan.
- Riwayat tidak membocorkan kode privat, catatan internal, atau rincian kasus lain yang tidak boleh dibaca pengguna tersebut.
- Demo dapat menunjukkan satu kejadian yang pernah diperiksa dan satu kemunculan kembali yang masih terbuka.

Bukti yang disimpan: perubahan skema dan layanan pengaitan, hasil pengujian riwayat serta izin akses, dan rekaman data sintetis sebelum/sesudah tautan dibuat.

## Pencatatan penyelesaian

Untuk setiap tugas, catat pemilik yang disepakati, commit/versi awal dan akhir, perubahan nyata, perintah pengujian, hasil aktual, keterbatasan, dan lokasi bukti tanpa rahasia. Ringkas perubahan Final Day di README atau catatan rilis sebelum menyerahkan versi final. Jangan terus mengubah versi setelah cutoff panitia.

Sampai final, pembuktian yang direncanakan adalah pengujian teknis dan simulasi/internal. Tidak ada wawancara, penelitian lapangan, atau pilot fasilitas yang dijanjikan. Tes alur yang berhasil tidak membuktikan kemudahan penggunaan oleh semua penyandang disabilitas atau percepatan perbaikan fisik.

Jika salah satu tugas selesai sebelum Final Day, ubah rencana berdasarkan pekerjaan substansial yang benar-benar tersisa. Jangan menyebut perbaikan kosmetik sebagai pengganti implementasi inti.

