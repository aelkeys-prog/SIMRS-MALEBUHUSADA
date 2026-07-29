# 🏥 SIMRS - Modul Akuntansi (Streamlit & Supabase)

## Cara Setup Database (Supabase)
1. Buat project di [Supabase.com](https://supabase.com/).
2. Masuk ke **SQL Editor**.
3. Copy isi dari file `setup_database.sql` dan jalankan (Run).

## Cara Deploy ke Streamlit Cloud
1. Upload folder ini ke GitHub.
2. Buka [share.streamlit.io](https://share.streamlit.io) -> Create New App.
3. Pilih repository ini dan set main file ke `app.py`.
4. Sebelum klik Deploy, masuk ke menu **Advanced Settings** -> **Secrets**.
5. Paste format berikut dan ganti dengan data dari Supabase Anda (Project Settings -> Database):

[connections.postgresql]
dialect = "postgresql"
host = "aws-0-xyz.pooler.supabase.com"
port = "6543"
database = "postgres"
username = "postgres.xyz"
password = "PasswordSupabaseAnda"

6. Klik **Deploy**!