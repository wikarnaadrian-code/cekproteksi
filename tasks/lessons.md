# Aturan dan pelajaran (baca sebelum mengerjakan repo ini)

## Repo
- `index.html` = Tes Kesiapan Finansial (produksi). Jangan diubah tanpa persetujuan Adrian. Setiap perubahan wajib menaikkan `const VER`.
- Artikel ditulis di `artikel/_src/<slug>.md`, lalu `python3 tools/build.py` membuat `artikel/<slug>/index.html`, `artikel/index.html`, `sitemap.xml`, `robots.txt`. Jangan mengedit HTML hasil build secara manual.
- `tools/build.py --check` menjalankan cek aturan konten. Build gagal kalau ada pelanggaran.
- `tasks/`, `tools/`, `artikel/_src/` tidak ikut di-deploy (lihat `.vercelignore`).

## Konten atas nama Adrian (agen aktif Prudential)
- Gaya: Bahasa Indonesia santai, "gw" dan "lu" (juga untuk IG, Threads, dan konten Mengapa; jangan "aku/kamu"), observasional, tidak menggurui. Jargon boleh asal dijelaskan.
- Tanpa em dash.
- Tanpa nama produk dan tanpa nama perusahaan asuransi di isi artikel. "Prudential" hanya di kotak identitas penulis (sudah otomatis dari template).
- Tidak merekomendasikan produk tertentu dan tidak menjelekkan perusahaan lain. Unit link boleh dibahas sebagai edukasi.
- Jangan pakai kata "sungkan".
- Klaim sosial ("banyak yang kaget") jangan dipakai sebelum benar-benar terjadi.
- Angka dan aturan (OJK, BPJS, statistik) harus dicek ke sumber terbaru sebelum ditulis, sebut sumbernya di artikel.

## Akun pribadi Adrian (IG, Threads)
- Tema besarnya: "know your priority, know your purpose". Isinya refleksi pribadi, cerita, dan pertanyaan, bukan materi edukasi atau infografis yang mengajari.
- Link ke tes hanya sesekali (sekitar 1 dari 4 post), dan muncul sebagai alat bantu refleksi, bukan ajakan jualan.
- Jangan mengarang pengalaman pribadi Adrian. Pakai bahan dari dia, atau tandai jelas sebagai draf yang perlu dia sesuaikan.

- Kata-kata dari Adrian itu brief, bukan naskah. Tulis ulang jadi copy yang kuat: buka dengan insight atau hook yang relatable, sesingkat mungkin (story dibaca 2-3 detik), baru kabar atau ajakan.
- Visual Mengapa: ikuti branding mengapa.me (latar #f0f0ee, Plus Jakarta Sans dari repo mengapa-tes/api/_fonts, kotak pastel temperamen, logo asli). Cek kelengkapan isi (semua tes), area aman story, dan baris yatim sebelum dikirim.

## Alur artikel mingguan
- Draf dikirim sebagai pull request, bukan langsung ke main. Adrian yang merge.
- Satu artikel = satu pertanyaan yang benar-benar dicari orang. Judul menjawab pertanyaan itu.
- Setiap artikel diakhiri kotak ajakan ke tes (otomatis). Tambah `[[cta]]` di tengah kalau artikelnya panjang.

## Catatan migrasi
- Gambar 9 artikel lama masih di-host Blogger (blogger.googleusercontent.com). Blog Blogspot jangan dihapus, cukup post-nya dijadikan draft.
- Nama produk dan "Prudential" di 5 artikel lama sudah diganti istilah umum saat migrasi.

## Pelajaran dari koreksi
- 2026-12-03: Teks ajakan jangan pakai dalih ("minta tolong cobain, kasih masukan", gaya survei). Selalu terang-terangan: Adrian agen asuransi, tesnya gratis, tanpa kewajiban. Pesan pribadi hanya untuk orang dengan pemicu nyata (menikah, punya anak, ganti kerja, pernah tanya asuransi), bukan sebar massal.
