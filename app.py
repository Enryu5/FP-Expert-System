import streamlit as st
import sqlite3
import pandas as pd
import re

# Konfigurasi halaman
st.set_page_config(
    page_title="Sistem Pakar Diagnosa Kerusakan",
    page_icon="🔧",
    layout="wide"
)

class ExpertSystem:
    def __init__(self):
        self.load_data()
        self.init_session_state()

    def load_data(self):
        """Load data dari database SQLite"""
        try:
            conn = sqlite3.connect('sistempakar.db')

            # Load data gejala
            self.df_gejala = pd.read_sql_query("SELECT * FROM gejala", conn)

            # Load data kerusakan
            self.df_kerusakan = pd.read_sql_query("SELECT * FROM kerusakan", conn)

            # Load data rules
            self.df_rules = pd.read_sql_query("SELECT * FROM rules", conn)

            conn.close()

            # Buat dictionary untuk mapping
            self.gejala_dict = dict(zip(self.df_gejala['Kode'], self.df_gejala['Gejala']))
            self.kerusakan_dict = dict(zip(self.df_kerusakan['Kode'], self.df_kerusakan['Kerusakan']))
            self.solusi_dict = dict(zip(self.df_kerusakan['Kode'], self.df_kerusakan['Solusi']))

            # Extract gejala dari rules
            self.rules_mapping = {}
            for _, row in self.df_rules.iterrows():
                # Extract gejala dari aturan produksi
                gejala_list = re.findall(r'G\d+', row['Aturan_Produksi'])
                self.rules_mapping[row['Kerusakan']] = gejala_list

        except Exception as e:
            st.error(f"Error loading database: {str(e)}")
            st.stop()

    def init_session_state(self):
        """Inisialisasi session state"""
        if 'current_question' not in st.session_state:
            st.session_state.current_question = 0
        if 'answers' not in st.session_state:
            st.session_state.answers = {}
        if 'candidate_rules' not in st.session_state:
            st.session_state.candidate_rules = list(self.df_kerusakan['Kode'])
        if 'cf_scores' not in st.session_state:
            st.session_state.cf_scores = {}
        if 'diagnosis_complete' not in st.session_state:
            st.session_state.diagnosis_complete = False

    def calculate_cf_combine(self, cf_old, cf_new):
        """Menghitung CF kombinasi"""
        return cf_old + cf_new * (1 - cf_old)

    def get_remaining_questions(self):
        """Mendapatkan daftar pertanyaan yang tersisa berdasarkan pruning"""
        remaining_questions = []

        # Jika ada jawaban Yes, lakukan pruning
        if st.session_state.answers:
            # Dapatkan kerusakan kandidat yang mungkin
            possible_kerusakan = set()

            for gejala_kode, jawaban in st.session_state.answers.items():
                if jawaban['answer'] == 'Yes':
                    # Cari kerusakan yang memiliki gejala ini
                    for kerusakan, gejala_list in self.rules_mapping.items():
                        if gejala_kode in gejala_list:
                            possible_kerusakan.add(kerusakan)

            # Update candidate rules
            if possible_kerusakan:
                st.session_state.candidate_rules = list(possible_kerusakan)

            # Dapatkan semua gejala dari kerusakan kandidat
            relevant_gejala = set()
            for kerusakan in st.session_state.candidate_rules:
                relevant_gejala.update(self.rules_mapping.get(kerusakan, []))

            # Filter pertanyaan yang relevan
            for gejala_kode in relevant_gejala:
                if gejala_kode not in st.session_state.answers:
                    remaining_questions.append(gejala_kode)
        else:
            # Semua gejala menjadi pertanyaan jika belum ada jawaban
            remaining_questions = [kode for kode in self.gejala_dict.keys()
                                if kode not in st.session_state.answers]

        return remaining_questions

    def update_cf_scores(self, gejala_kode, answer, cf_user):
        """Update CF scores untuk setiap kerusakan"""
        cf_pakar = self.df_gejala[self.df_gejala['Kode'] == gejala_kode]['CF_Pakar'].iloc[0]
        cf_combined = cf_pakar * cf_user

        if answer == 'Yes':
            for kerusakan, gejala_list in self.rules_mapping.items():
                if gejala_kode in gejala_list:
                    if kerusakan not in st.session_state.cf_scores:
                        st.session_state.cf_scores[kerusakan] = 0.0
                    st.session_state.cf_scores[kerusakan] = self.calculate_cf_combine(
                        st.session_state.cf_scores[kerusakan], cf_combined
                    )

    def get_diagnosis_result(self):
        """Mendapatkan hasil diagnosa"""
        if not st.session_state.cf_scores:
            return None, 0.0

        # Dapatkan kerusakan dengan CF tertinggi
        max_kerusakan = max(st.session_state.cf_scores.items(), key=lambda x: x[1])
        kerusakan_kode = max_kerusakan[0]
        cf_value = max_kerusakan[1]

        return kerusakan_kode, cf_value

    def reset_session(self):
        """Reset session state"""
        for key in st.session_state.keys():
            del st.session_state[key]
        self.init_session_state()
        st.rerun()

def main():
    st.title("🔧 Sistem Pakar Diagnosa Kerusakan Komputer")
    st.markdown("---")

    # Initialize expert system
    if 'expert_system' not in st.session_state:
        st.session_state.expert_system = ExpertSystem()

    es = st.session_state.expert_system

    # Sidebar untuk info dan reset
    with st.sidebar:
        st.header("📊 Informasi Sistem")
        st.info(f"Total Gejala: {len(es.df_gejala)}")
        st.info(f"Total Kerusakan: {len(es.df_kerusakan)}")
        st.info(f"Total Rules: {len(es.df_rules)}")

        if st.button("🔄 Mulai Ulang Diagnosa", type="primary"):
            es.reset_session()

    # Main content
    if not st.session_state.diagnosis_complete:
        # Dapatkan pertanyaan yang tersisa
        remaining_questions = es.get_remaining_questions()

        if remaining_questions:
            current_gejala_kode = remaining_questions[0]
            current_gejala = es.gejala_dict[current_gejala_kode]

            # Progress bar
            progress = len(st.session_state.answers) / len(es.df_gejala)
            st.progress(progress)
            st.write(f"Pertanyaan {len(st.session_state.answers) + 1} dari {len(es.df_gejala)}")

            # Tampilkan pertanyaan
            st.subheader(f"❓ {current_gejala}")

            # Input jawaban
            col1, col2 = st.columns(2)

            with col1:
                answer = st.radio("Jawaban:", ['Yes', 'No'])

            with col2:
                if answer == 'Yes':
                    cf_user = st.slider("Tingkat Kepercayaan Anda (0-1):",
                                      min_value=0.0, max_value=1.0, value=0.8, step=0.1)
                else:
                    cf_user = 0.0

            # Tombol submit
            if st.button("➡️ Lanjut ke Pertanyaan Berikutnya", type="primary"):
                # Simpan jawaban
                st.session_state.answers[current_gejala_kode] = {
                    'answer': answer,
                    'cf_user': cf_user
                }

                # Update CF scores
                if answer == 'Yes':
                    es.update_cf_scores(current_gejala_kode, answer, cf_user)

                # Cek apakah ada cukup evidence untuk diagnosa
                if len([a for a in st.session_state.answers.values() if a['answer'] == 'Yes']) >= 3:
                    # Cek CF threshold
                    max_cf = max(st.session_state.cf_scores.values()) if st.session_state.cf_scores else 0.0
                    if max_cf >= 0.3:  # Threshold CF
                        st.session_state.diagnosis_complete = True

                st.rerun()

        else:
            # Tidak ada pertanyaan lagi
            st.session_state.diagnosis_complete = True
            st.rerun()

    else:
        # Tampilkan hasil diagnosa
        st.header("🎯 Hasil Diagnosa")
        st.markdown("---")

        kerusakan_kode, cf_value = es.get_diagnosis_result()

        if kerusakan_kode and cf_value > 0:
            col1, col2 = st.columns([2, 1])

            with col1:
                st.success(f"**Kerusakan Terdeteksi:** {es.kerusakan_dict[kerusakan_kode]}")
                st.info(f"**Tingkat Kepercayaan:** {cf_value:.2%}")

            with col2:
                # Visualisasi CF
                fig = st.bar_chart({'Kepercayaan': [cf_value]})

            st.markdown("---")
            st.subheader("💡 Solusi yang Direkomendasikan:")
            st.write(es.solusi_dict[kerusakan_kode])

            # Detail CF untuk semua kerusakan
            with st.expander("📈 Detail Perhitungan CF Semua Kemungkinan Kerusakan"):
                if st.session_state.cf_scores:
                    df_cf = pd.DataFrame([
                        {'Kerusakan': es.kerusakan_dict[k], 'CF (%)': v * 100}
                        for k, v in st.session_state.cf_scores.items()
                    ]).sort_values('CF (%)', ascending=False)
                    st.dataframe(df_cf, use_container_width=True)
        else:
            st.warning("❌ Tidak dapat menentukan kerusakan berdasarkan gejala yang diberikan.")
            st.info("Silakan coba kembali dengan jawaban yang lebih spesifik.")

        # Tombol untuk restart
        st.markdown("---")
        if st.button("🔄 Mulai Diagnosa Baru", type="primary"):
            es.reset_session()

        # Summary jawaban
        with st.expander("📋 Ringkasan Jawaban Anda"):
            if st.session_state.answers:
                summary_data = []
                for gejala_kode, answer_data in st.session_state.answers.items():
                    summary_data.append({
                        'Gejala': es.gejala_dict[gejala_kode],
                        'Jawaban': answer_data['answer'],
                        'CF User': f"{answer_data['cf_user']:.1f}" if answer_data['answer'] == 'Yes' else "0.0"
                    })
                df_summary = pd.DataFrame(summary_data)
                st.dataframe(df_summary, use_container_width=True)

if __name__ == "__main__":
    main()