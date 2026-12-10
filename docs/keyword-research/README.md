# Riset keyword gratis untuk Codex

Terpasang di repo ini:

- Skill `keyword-research`, diadaptasi untuk Codex dari Aaron He Zhu (Apache-2.0).
- `free-seo-mcp` yang dipin ke commit sumber, lengkap dengan dependency lock dan lisensi MIT.
- Perluasan pertanyaan bahasa Indonesia: cara, apa itu, bagaimana, mengapa, di mana, kapan, berapa biaya, dan rekomendasi.
- CLI untuk mengambil saran serta mengekspor JSON/CSV, dan konfigurasi MCP proyek.

Ini pemasangan ke repo dan lingkungan kerja Cloud saat tugas dikerjakan, bukan pemasangan aplikasi ke komputer pribadi. Pada checkout baru, dependency perlu disiapkan kembali. Tidak diperlukan langganan Ahrefs, DataForSEO, atau API berbayar untuk autocomplete/Trends. Kuota penggunaan AI mengikuti akun yang digunakan.

## Mulai dari Codex

Pilih repo `harfordteacher-del/digimark-seo`, branch `main`, lalu mulai tugas baru. Bila client meminta meninjau/trust konfigurasi proyek, periksa `.codex/config.toml` terlebih dahulu. File itu hanya menjalankan server lokal dari repo ini.

Kirim prompt:

> Gunakan $keyword-research untuk mencari keyword digital marketing Medan, bahasa Indonesia. Ambil ide dari Google Autocomplete, kelompokkan intent dan topik, lalu prioritaskan halaman layanan dan artikel. Tandai volume dan difficulty yang tidak tersedia sebagai Unknown.

File konfigurasi tidak otomatis menambahkan tools ke percakapan yang sudah berjalan. Periksa tool server `free_seo` jika tersedia. Jika belum termuat, minta Codex menjalankan CLI di bawah; hasil berasal dari implementasi yang sama.

## Perintah langsung

Jalankan dari root repo. Perintah memakai Python 3.11+ dan `uv`. Pada mesin tanpa `uv`, ikuti [panduan instalasi resmi uv](https://docs.astral.sh/uv/getting-started/installation/); jangan memasang paket ke Python sistem.

```bash
python scripts/setup_keyword_research.py
python scripts/keyword_research.py --check
python scripts/check_keyword_runtime.py
python scripts/keyword_research.py "digital marketing medan"
python scripts/keyword_research.py "jasa seo medan" --mode questions
```

`--check` memeriksa daftar alat tanpa request data live. `check_keyword_runtime.py` memeriksa transport stdio MCP yang sesungguhnya. Perintah riset akan meminta data publik dari sumber yang dipilih. `--mode questions` membuat beberapa request; `--mode alphabet` memperluas A–Z dan membuat lebih banyak request. Jalankan sesuai kebutuhan, jangan mengulang terus saat sumber membatasi akses.

Default `--hl id --gl id` berarti bahasa Indonesia dan negara Indonesia. Kata Medan pada seed membantu relevansi lokal, tetapi tidak menggantikan pengaturan lokasi pencari di kota Medan.

Hasil berada di `.local/research/` dengan nama bertanggal. JSON memuat metadata sumber, waktu, locale, serta status error. CSV dapat dibuka di Excel atau diunggah ke Codex untuk dianalisis. Kolom volume dan KD tetap Unknown karena autocomplete tidak mengukurnya. Data lokal, cache, dan `.venv` tidak dimasukkan ke Git.

## Codex CLI jika config proyek belum dimuat

Jalankan dari root repo:

```bash
python scripts/codex_keywords.py
```

Launcher ini membuka Codex dengan konfigurasi MCP untuk sesi tersebut dan jalur absolut ke script lokal. Tidak mengubah `~/.codex/config.toml`. Login dan akses Codex CLI tetap mengikuti akun Anda. Untuk memeriksa konfigurasi sesi tanpa memulai riset:

```bash
python scripts/codex_keywords.py mcp get free_seo --json
```

## Kemampuan dan batas data

| Alat | Data | Batas |
| --- | --- | --- |
| suggest / expand_questions / expand_alphabet | Frasa autocomplete | Bukan volume bulanan atau KD |
| trends_compare / trends_related | Indeks minat relatif | Keyword kecil dapat tidak memiliki data yang cukup |
| page_outline / sitemap_urls | Struktur halaman publik kompetitor | Bukan database keyword ranking kompetitor |
| estimate_volumes | Estimasi rasio Trends terhadap angka acuan | Jangan dianggap volume Google terukur |
| Bing tools | Data dari Bing Webmaster API | Opsional, memerlukan key gratis milik pengguna; bukan data Google |
| keywords_save / keywords_load | Penyimpanan lokal CSV | Jangan menyimpan data klien privat ke repo publik |

Tanpa key Bing atau angka acuan yang valid, tool tidak dapat menghasilkan volume absolut yang dapat dipertanggungjawabkan. GSC mengukur impresi website, bukan seluruh volume pasar. Skill tidak membuat angka KD Ahrefs, backlink, atau estimasi traffic kompetitor yang tidak tersedia.

Autocomplete dan Trends menggunakan endpoint tidak resmi. Error 403/429, perubahan endpoint, atau hasil kosong bisa terjadi; hasil kosong bukan bukti tidak ada pencarian. Konfigurasi proyek, launcher sesi, dan pemeriksaan stdio meneruskan hanya nama variabel proxy/CA yang diperlukan dari lingkungan asal. Nilai proxy atau kredensial tidak ditulis ke repo, dan verifikasi TLS tetap aktif. Pada lingkungan Cloud yang mewajibkan proxy, startup yang sukses belum membuktikan akses sumber live; uji autocomplete melalui MCP juga perlu dijalankan.

## Pemeliharaan

- Dependency dipin dalam `vendor/free-seo-mcp/uv.lock`; jangan menjalankan upgrade otomatis tanpa meninjau perubahannya.
- Skill asli dan referensi disimpan bersama skill; `SKILL.md` adalah adaptasi yang dipakai Codex, sedangkan `UPSTREAM.md` adalah arsip asli yang menyebut alur Claude/plugin upstream.
- Sumber, commit, lisensi, serta perubahan lokal dicatat di `SOURCES.json` pada folder dokumentasi ini.
- Untuk pengujian kode server, `uv sync --project vendor/free-seo-mcp --frozen` memasang dependency dev; jalankan `.venv/bin/python -m pytest -q` dari folder vendor. Atur `UV_CACHE_DIR` ke direktori proyek yang dapat ditulis bila cache default tidak tersedia.
- Pengujian live hanya membuktikan sumber dapat diakses pada waktu pengujian. Lihat `VERIFICATION.json` untuk hasil yang benar-benar dijalankan, bukan jaminan uptime sumber.

Lisensi upstream tetap disertakan. Tidak ada kredensial atau langganan berbayar yang ditambahkan oleh pemasangan ini.
