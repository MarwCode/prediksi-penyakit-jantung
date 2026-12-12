import streamlit as st
import pandas as pd
import joblib

# =====================================================
# 1. Pengaturan halaman
# =====================================================
st.set_page_config(page_title="Cek Risiko Penyakit Jantung", layout="centered")

# =====================================================
# 2. Tampilan (CSS sederhana untuk mempercantik halaman)
# =====================================================
st.markdown("""
<style>
    .block-container { padding-top: 2rem; max-width: 820px; }
    #MainMenu, footer, header { visibility: hidden; }

    .header-box { border-left: 5px solid #c1121f; padding: 4px 0 4px 18px; margin-bottom: 26px; }
    .header-box h1 { color: #1f2937; font-size: 28px; margin: 0 0 6px 0; padding: 0; }
    .header-box p { margin: 0; font-size: 15px; color: #4b5563; }

    .judul-bagian { font-size: 17px; font-weight: 700; margin-bottom: 4px; color: #1f2937; }
    .ket-bagian { font-size: 14px; color: #6b7280; margin-bottom: 10px; }

    [data-testid="stFormSubmitButton"] button {
        width: 100%; background: #c1121f; color: white; border: none;
        border-radius: 8px; padding: 10px;
    }
    [data-testid="stFormSubmitButton"] button p { font-size: 16px; font-weight: 600; }
    [data-testid="stFormSubmitButton"] button:hover { background: #9b0e19; color: white; }

    .hasil-box { padding: 22px 26px; border-radius: 10px; margin-top: 10px; }
    .hasil-risiko { background: #fdf2f2; border: 1px solid #f3c2c2; border-left: 6px solid #c1121f; }
    .hasil-normal { background: #f1f8f5; border: 1px solid #bfe0d3; border-left: 6px solid #1d7a6e; }
    .hasil-box .label { font-size: 14px; color: #4b5563; margin: 0; }
    .hasil-box .status { font-size: 24px; font-weight: 700; margin: 4px 0 10px 0; }
    .hasil-box .persen { font-size: 40px; font-weight: 700; margin: 0; line-height: 1.1; }
    .merah { color: #c1121f; }
    .hijau { color: #1d7a6e; }
</style>
""", unsafe_allow_html=True)

# =====================================================
# 3. Memuat model Random Forest dan daftar kolom dari Colab
# =====================================================
model = joblib.load('model_rf.pkl')
kolom_fitur = joblib.load('kolom_fitur.pkl')

# =====================================================
# 4. Judul halaman
# =====================================================
st.markdown("""
<div class="header-box">
    <h1>Cek Risiko Penyakit Jantung</h1>
    <p>Isi data dari hasil pemeriksaan kesehatan, lalu tekan tombol Cek Risiko untuk melihat hasilnya.</p>
</div>
""", unsafe_allow_html=True)

# =====================================================
# 5. Pilihan jawaban dalam bahasa sehari-hari
#    (kiri: teks yang tampil, kanan: kode yang dipakai model)
# =====================================================
pilihan_nyeri_dada = {
    "Tidak ada nyeri dada": "ASY",
    "Nyeri dada khas jantung (muncul saat beraktivitas, hilang saat istirahat)": "TA",
    "Nyeri dada tidak khas jantung": "ATA",
    "Nyeri dada bukan karena jantung": "NAP"
}
pilihan_rekam_jantung = {
    "Normal": "Normal",
    "Ada kelainan pada garis rekam jantung": "ST",
    "Ada tanda penebalan dinding jantung bagian kiri": "LVH"
}
pilihan_bentuk_garis = {
    "Naik (biasanya normal)": "Up",
    "Datar": "Flat",
    "Menurun": "Down"
}

# =====================================================
# 6. Formulir data pasien
# =====================================================
with st.form("form_pasien"):

    # Bagian 1: Data diri
    with st.container(border=True):
        st.markdown('<p class="judul-bagian">1. Data Diri</p>', unsafe_allow_html=True)
        kiri, kanan = st.columns(2)
        with kiri:
            age = st.number_input("Usia (tahun)", min_value=20, max_value=100, value=50)
        with kanan:
            jenis_kelamin = st.radio("Jenis kelamin", ["Laki-laki", "Perempuan"], horizontal=True)

    # Bagian 2: Hasil cek kesehatan umum
    with st.container(border=True):
        st.markdown('<p class="judul-bagian">2. Hasil Cek Kesehatan</p>', unsafe_allow_html=True)
        st.markdown('<p class="ket-bagian">Bisa dilihat dari hasil tensi dan hasil cek darah.</p>', unsafe_allow_html=True)
        kiri, kanan = st.columns(2)
        with kiri:
            resting_bp = st.number_input("Tekanan darah saat istirahat", min_value=50, max_value=250, value=130,
                                         help="Angka atas pada hasil tensi. Contoh: 130 dari 130/80.")
            gula_darah = st.radio("Gula darah puasa di atas 120?", ["Tidak", "Ya"], horizontal=True,
                                  help="Diukur setelah tidak makan minimal 8 jam.")
        with kanan:
            cholesterol = st.number_input("Kadar kolesterol", min_value=0, max_value=700, value=220,
                                          help="Dari hasil cek darah. Isi 0 jika tidak tahu.")
            nyeri = st.selectbox("Jenis nyeri dada yang dirasakan", list(pilihan_nyeri_dada.keys()))

    # Bagian 3: Hasil rekam jantung dan tes treadmill
    with st.container(border=True):
        st.markdown('<p class="judul-bagian">3. Hasil Rekam Jantung dan Tes Treadmill</p>', unsafe_allow_html=True)
        st.markdown('<p class="ket-bagian">Rekam jantung adalah tes yang merekam aktivitas listrik jantung. '
                    'Tes treadmill adalah rekam jantung yang dilakukan sambil berjalan atau berlari di treadmill.</p>',
                    unsafe_allow_html=True)
        rekam = st.selectbox("Hasil rekam jantung saat istirahat", list(pilihan_rekam_jantung.keys()))
        kiri, kanan = st.columns(2)
        with kiri:
            max_hr = st.number_input("Detak jantung tertinggi saat tes treadmill (kali per menit)",
                                     min_value=50, max_value=220, value=140)
            nyeri_olahraga = st.radio("Muncul nyeri dada saat olahraga?", ["Tidak", "Ya"], horizontal=True)
        with kanan:
            oldpeak = st.number_input("Penurunan garis rekam jantung saat olahraga", min_value=-3.0, max_value=7.0,
                                      value=1.0, step=0.1,
                                      help="Di hasil tes biasanya tertulis 'Oldpeak'. Isi 0 jika tidak ada penurunan.")
            bentuk = st.selectbox("Bentuk garis rekam jantung saat olahraga", list(pilihan_bentuk_garis.keys()),
                                  help="Di hasil tes biasanya tertulis 'ST Slope': Up = naik, Flat = datar, Down = menurun.")

    tombol = st.form_submit_button("Cek Risiko", width="stretch")

# =====================================================
# 7. Proses prediksi saat tombol diklik
# =====================================================
if tombol:
    # Ubah jawaban menjadi kode yang dikenal model
    sex = 'M' if jenis_kelamin == "Laki-laki" else 'F'
    fasting_bs = 1 if gula_darah == "Ya" else 0
    exercise_angina = 'Y' if nyeri_olahraga == "Ya" else 'N'
    chest_pain = pilihan_nyeri_dada[nyeri]
    resting_ecg = pilihan_rekam_jantung[rekam]
    st_slope = pilihan_bentuk_garis[bentuk]

    # Susun data dengan format yang sama seperti data latih
    data = {kolom: 0 for kolom in kolom_fitur}
    data['Age'] = age
    data['RestingBP'] = resting_bp
    data['Cholesterol'] = cholesterol if cholesterol != 0 else 238.0   # 0 diganti median data latih
    data['FastingBS'] = fasting_bs
    data['MaxHR'] = max_hr
    data['Oldpeak'] = oldpeak
    data['Sex'] = 1 if sex == 'M' else 0                                # label encoding
    data['ExerciseAngina'] = 1 if exercise_angina == 'Y' else 0
    data['CP_' + chest_pain] = 1                                        # one-hot encoding
    data['ECG_' + resting_ecg] = 1
    data['Slope_' + st_slope] = 1

    pasien = pd.DataFrame([data])[kolom_fitur]
    hasil = model.predict(pasien)[0]
    peluang = model.predict_proba(pasien)[0][1] * 100
    peluang_teks = f"{peluang:.1f}%".replace('.', ',')   # format angka Indonesia

    # Tampilkan hasil
    if hasil == 1:
        st.markdown(f"""
        <div class="hasil-box hasil-risiko">
            <p class="label">Hasil pemeriksaan</p>
            <p class="status merah">Berisiko penyakit jantung</p>
            <p class="label">Kemungkinan memiliki penyakit jantung</p>
            <p class="persen merah">{peluang_teks}</p>
        </div>
        """, unsafe_allow_html=True)
        st.warning("Disarankan untuk segera berkonsultasi dengan dokter untuk pemeriksaan lebih lanjut.")
    else:
        st.markdown(f"""    
        <div class="hasil-box hasil-normal">
            <p class="label">Hasil pemeriksaan</p>
            <p class="status hijau">Tidak berisiko</p>
            <p class="label">Kemungkinan memiliki penyakit jantung</p>
            <p class="persen hijau">{peluang_teks}</p>
        </div>
        """, unsafe_allow_html=True)
        st.info("Tetap jaga pola hidup sehat dan lakukan cek kesehatan secara rutin.")

    st.caption("Hasil ini berasal dari model Random Forest dengan ketepatan 87,5% pada data uji. "
               "Hasil ini hanya alat bantu skrining awal, bukan pengganti diagnosis dokter.")

# =====================================================
# 8. Penjelasan istilah
# =====================================================
with st.expander("Penjelasan istilah"):
    st.markdown("""
- **Rekam jantung**: tes yang merekam aktivitas listrik jantung menggunakan kabel yang ditempel di dada.
- **Tes treadmill**: rekam jantung yang dilakukan sambil berjalan atau berlari di treadmill untuk melihat kerja jantung saat beraktivitas.
- **Garis rekam jantung**: garis naik turun pada kertas hasil rekam jantung. Bentuk dan posisi garis ini menunjukkan apakah jantung cukup mendapat oksigen.
- **Penebalan dinding jantung bagian kiri**: dinding ruang jantung kiri menebal, biasanya karena jantung bekerja terlalu keras, misalnya akibat darah tinggi.
- **Gula darah puasa**: kadar gula darah yang diukur setelah tidak makan minimal 8 jam.
""")