import os
from pathlib import Path
from app.database import get_connection, init_db

UU_17_2019_ARTICLES = [
    {
        "bab": "BAB I - KETENTUAN UMUM",
        "pasal_number": "Pasal 1",
        "page_start": 2,
        "page_end": 5,
        "content": """Dalam Undang-Undang ini yang dimaksud dengan:
1. Sumber Daya Air adalah air, sumber air, dan daya air yang terkandung di dalamnya.
2. Air adalah semua air yang terdapat pada, di atas, ataupun di bawah permukaan tanah, termasuk dalam pengertian ini air permukaan, air tanah, air hujan, dan air laut yang berada di darat.
3. Air Permukaan adalah semua air yang terdapat pada permukaan tanah.
4. Air Tanah adalah air yang terdapat di dalam lapisan tanah atau batuan di bawah permukaan tanah.
5. Pengelolaan Sumber Daya Air adalah upaya merencanakan, melaksanakan, memantau, dan mengevaluasi penyelenggaraan konservasi sumber daya air, pendayagunaan sumber daya air, dan pengendalian daya rusak air.
6. Hak Rakyat atas Air adalah hak yang dijamin oleh negara kepada setiap orang untuk mendapatkan air bagi kebutuhan pokok sehari-hari guna memenuhi hidup yang sehat, bersih, dan produktif.
7. Alokasi Air adalah pembagian dan penentuan pemanfaatan air untuk berbagai keperluan pengguna air pada wilayah sungai."""
    },
    {
        "bab": "BAB II - PENGUASAAN DAN HAK RAKYAT ATAS AIR",
        "pasal_number": "Pasal 5",
        "page_start": 6,
        "page_end": 7,
        "content": """Sumber Daya Air dikuasai oleh negara dan dipergunakan untuk sebesar-besar kemakmuran rakyat."""
    },
    {
        "bab": "BAB II - PENGUASAAN DAN HAK RAKYAT ATAS AIR",
        "pasal_number": "Pasal 6",
        "page_start": 7,
        "page_end": 7,
        "content": """(1) Negara menjamin hak rakyat atas air guna memenuhi kebutuhan pokok minimal sehari-hari bagi kehidupan yang sehat dan bersih dengan jumlah yang cukup, kualitas yang baik, aman, terjaga kesinambungannya, dan terjangkau.
(2) Hak rakyat atas air sebagaimana dimaksud pada ayat (1) dijamin oleh Pemerintah Pusat dan/atau Pemerintah Daerah."""
    },
    {
        "bab": "BAB II - PENGUASAAN DAN HAK RAKYAT ATAS AIR",
        "pasal_number": "Pasal 7",
        "page_start": 8,
        "page_end": 8,
        "content": """(1) Sumber Daya Air tidak dapat dimiliki dan/atau dikuasai oleh perseorangan, kelompok masyarakat, atau badan usaha.
(2) Sumber Daya Air sebagaimana dimaksud pada ayat (1) dapat dimanfaatkan untuk kebutuhan pokok sehari-hari, pertanian rakyat, dan penggunaan sumber daya air untuk kebutuhan usaha dengan izin."""
    },
    {
        "bab": "BAB II - PENGUASAAN DAN HAK RAKYAT ATAS AIR",
        "pasal_number": "Pasal 8",
        "page_start": 8,
        "page_end": 9,
        "content": """(1) Hak guna air terdiri atas hak guna pakai air dan hak guna usaha air.
(2) Hak guna pakai air diperoleh tanpa izin untuk memenuhi kebutuhan pokok sehari-hari bagi perseorangan dan pertanian rakyat di dalam sistem irigasi yang sudah ada.
(3) Hak guna pakai air memerlukan izin apabila penggunaan air mengubah kondisi alami sumber air atau ditujukan untuk pertanian rakyat di luar sistem irigasi yang sudah ada.
(4) Hak guna usaha air memerlukan izin dari Pemerintah Pusat atau Pemerintah Daerah sesuai dengan kewenangannya."""
    },
    {
        "bab": "BAB III - TUGAS DAN WEWENANG",
        "pasal_number": "Pasal 12",
        "page_start": 10,
        "page_end": 12,
        "content": """Pemerintah Pusat mempunyai tugas:
a. menyusun dan menetapkan kebijakan nasional Sumber Daya Air;
b. menyusun pola pengelolaan Sumber Daya Air dan rencana pengelolaan Sumber Daya Air pada wilayah sungai lintas provinsi, wilayah sungai lintas negara, dan wilayah sungai strategis nasional;
c. menetapkan dan mengelola kawasan suaka alam, kawasan pelestarian alam, serta zona pemanfaatan Sumber Daya Air."""
    },
    {
        "bab": "BAB IV - PENGELOLAAN SUMBER DAYA AIR - Bagian Kesatu (Konservasi)",
        "pasal_number": "Pasal 24",
        "page_start": 18,
        "page_end": 19,
        "content": """(1) Konservasi Sumber Daya Air ditujukan untuk menjaga kelangsungan keberadaan daya dukung, daya tampung, dan fungsi Sumber Daya Air.
(2) Konservasi Sumber Daya Air sebagaimana dimaksud pada ayat (1) dilakukan melalui kegiatan:
a. perlindungan dan pelestarian Sumber Daya Air;
b. pengawetan air; dan
c. pengelolaan kualitas air dan pengendalian pencemaran air."""
    },
    {
        "bab": "BAB IV - PENGELOLAAN SUMBER DAYA AIR - Bagian Kesatu (Konservasi)",
        "pasal_number": "Pasal 27",
        "page_start": 21,
        "page_end": 22,
        "content": """(1) Pengendalian pencemaran air ditujukan untuk mempertahankan dan memulihkan kualitas air yang masuk dan yang berada pada Sumber Air.
(2) Setiap orang, badan usaha, atau instansi dilarang membuang limbah atau bahan pencemar ke sumber air tanpa izin lingkungan atau melebihi baku mutu air yang ditetapkan."""
    },
    {
        "bab": "BAB IV - PENGELOLAAN SUMBER DAYA AIR - Bagian Kedua (Pendayagunaan)",
        "pasal_number": "Pasal 40",
        "page_start": 29,
        "page_end": 31,
        "content": """(1) Penggunaan Sumber Daya Air untuk kebutuhan usaha diselenggarakan dengan memperhatikan prinsip keadilan, kelestarian lingkungan, dan kepentingan umum.
(2) Penggunaan Sumber Daya Air untuk kebutuhan usaha sebagaimana dimaksud pada ayat (1) dapat diberikan izin kepada:
a. badan usaha milik negara (BUMN);
b. badan usaha milik daerah (BUMD);
c. badan usaha milik desa;
d. koperasi; atau
e. badan usaha swasta dengan persyaratan ketat dan tidak mengorbankan hak rakyat atas air."""
    },
    {
        "bab": "BAB IV - PENGELOLAAN SUMBER DAYA AIR - Bagian Kedua (Pendayagunaan)",
        "pasal_number": "Pasal 46",
        "page_start": 33,
        "page_end": 34,
        "content": """(1) Pengambilan air tanah untuk kebutuhan usaha dan/atau non-usaha dalam jumlah tertentu wajib memiliki izin pengusahaan air tanah atau persetujuan penggunaan air tanah dari Pemerintah Pusat.
(2) Pengambilan air tanah tanpa izin atau melebihi kuota debit yang diizinkan dapat dikenakan sanksi administratif dan/atau sanksi pidana sesuai ketentuan perundang-undangan."""
    },
    {
        "bab": "BAB VII - PERIZINAN",
        "pasal_number": "Pasal 51",
        "page_start": 37,
        "page_end": 38,
        "content": """(1) Setiap Orang yang melakukan Penggunaan Sumber Daya Air untuk kebutuhan usaha wajib memiliki izin dari Pemerintah Pusat atau Pemerintah Daerah sesuai dengan kewenangannya.
(2) Izin sebagaimana dimaksud pada ayat (1) tidak dapat dialihkan, disewakan, atau dipindahtangankan kepada pihak lain dalam bentuk apa pun.
(3) Pelanggaran terhadap ketentuan pengalihan izin berakibat pada pencabutan izin secara sepihak oleh pemberi izin."""
    },
    {
        "bab": "BAB XII - KETENTUAN PIDANA",
        "pasal_number": "Pasal 68",
        "page_start": 45,
        "page_end": 46,
        "content": """Setiap Orang yang dengan sengaja:
a. melakukan kegiatan yang mengakibatkan rusaknya Sumber Daya Air dan prasarananya; atau
b. melakukan kegiatan yang mengakibatkan terganggunya upaya pengawetan air,
dipidana dengan pidana penjara paling singkat 3 (tiga) tahun dan paling lama 9 (sembilan) tahun dan denda paling sedikit Rp5.000.000.000,00 (lima miliar rupiah) dan paling banyak Rp15.000.000.000,00 (lima belas miliar rupiah)."""
    },
    {
        "bab": "BAB XII - KETENTUAN PIDANA",
        "pasal_number": "Pasal 70",
        "page_start": 47,
        "page_end": 48,
        "content": """Setiap Orang yang dengan sengaja menggunakan Sumber Daya Air untuk kebutuhan usaha tanpa izin sebagaimana dimaksud dalam Pasal 40 ayat (2) atau Pasal 51 ayat (1) dipidana dengan pidana penjara paling singkat 1 (satu) tahun dan paling lama 3 (tiga) tahun dan denda paling sedikit Rp1.000.000.000,00 (satu miliar rupiah) dan paling banyak Rp5.000.000.000,00 (lima miliar rupiah)."""
    }
]

PP_122_2015_ARTICLES = [
    {
        "bab": "BAB I - KETENTUAN UMUM",
        "pasal_number": "Pasal 1",
        "page_start": 1,
        "page_end": 3,
        "content": """Dalam Peraturan Pemerintah ini yang dimaksud dengan:
1. Sistem Penyediaan Air Minum yang selanjutnya disingkat SPAM merupakan satu kesatuan sarana dan prasarana penyediaan Air Minum.
2. Air Minum adalah air minum rumah tangga yang melalui proses pengolahan atau tanpa proses pengolahan yang memenuhi syarat kesehatan dan dapat langsung diminum.
3. Air Baku untuk Air Minum, yang selanjutnya disebut Air Baku, adalah air yang dapat berasal dari sumber air permukaan, cekungan air tanah dan/atau air hujan yang memenuhi baku mutu tertentu sebagai air baku untuk air minum.
4. Penyelenggaraan SPAM adalah serangkaian kegiatan dalam melaksanakan pengembangan dan pengelolaan sarana dan prasarana yang mengikuti proses dasar manajemen untuk penyediaan Air Minum kepada masyarakat."""
    },
    {
        "bab": "BAB II - PENYELENGGARAAN SPAM",
        "pasal_number": "Pasal 10",
        "page_start": 8,
        "page_end": 9,
        "content": """(1) SPAM dapat diselenggarakan melalui:
a. SPAM jaringan perpipaan; dan/atau
b. SPAM bukan jaringan perpipaan.
(2) SPAM jaringan perpipaan sebagaimana dimaksud pada ayat (1) huruf a dapat meliputi unit air baku, unit produksi, unit distribusi, dan unit pelayanan."""
    },
    {
        "bab": "BAB IV - HAK DAN KEWAJIBAN",
        "pasal_number": "Pasal 42",
        "page_start": 25,
        "page_end": 26,
        "content": """(1) Setiap Pelanggan berhak:
a. memperoleh pelayanan Air Minum yang memenuhi standar kualitas, kuantitas, dan kontinuitas sesuai ketentuan;
b. memperoleh informasi mengenai tarif dan struktur pembiayaan Air Minum;
c. mengajukan keluhan dan memperoleh tanggapan atas keluhan pelayanan Air Minum.
(2) Setiap Pelanggan wajib:
a. membayar tagihan air tepat waktu;
b. memelihara instalasi pipa dinas dan meter air di persilnya;
c. tidak melakukan penyambungan liar atau perusakan segel meter air."""
    }
]

UUD_1945_ARTICLES = [
    {
        "bab": "BAB XIV - PEREKONOMIAN NASIONAL DAN KESEJAHTERAAN SOSIAL",
        "pasal_number": "Pasal 33 ayat (3)",
        "page_start": 1,
        "page_end": 1,
        "content": """Bumi dan air dan kekayaan alam yang terkandung di dalamnya dikuasai oleh negara dan dipergunakan untuk sebesar-besar kemakmuran rakyat."""
    }
]

def seed_database_if_empty():
    init_db()
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM documents")
    count = cursor.fetchone()[0]

    if count > 0:
        conn.close()
        return

    print("Seeding initial regulations into database...")

    # Document 1: UU 17/2019
    cursor.execute("""
        INSERT INTO documents (title, short_title, doc_type, number_year, filename, file_path, page_count, pasal_count, description)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        "Undang-Undang Republik Indonesia Nomor 17 Tahun 2019 tentang Sumber Daya Air",
        "UU No. 17/2019",
        "UU",
        "17/2019",
        "UU_Nomor_17_Tahun_2019.pdf",
        "storage/uploads/UU_Nomor_17_Tahun_2019.pdf",
        52,
        len(UU_17_2019_ARTICLES),
        "Landasan hukum utama pengelolaan sumber daya air, perlindungan hak rakyat atas air, konservasi, perizinan dan sanksi pidana."
    ))
    doc1_id = cursor.lastrowid

    for art in UU_17_2019_ARTICLES:
        cursor.execute("""
            INSERT INTO articles (doc_id, bab, pasal_number, content, page_start, page_end)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (doc1_id, art["bab"], art["pasal_number"], art["content"], art["page_start"], art["page_end"]))
        art_id = cursor.lastrowid

        cursor.execute("""
            INSERT INTO articles_fts (article_id, doc_id, doc_title, short_title, doc_type, bab, pasal_number, content)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            art_id, doc1_id, 
            "Undang-Undang Republik Indonesia Nomor 17 Tahun 2019 tentang Sumber Daya Air",
            "UU No. 17/2019", "UU", art["bab"], art["pasal_number"], art["content"]
        ))

    # Document 2: PP 122/2015
    cursor.execute("""
        INSERT INTO documents (title, short_title, doc_type, number_year, filename, file_path, page_count, pasal_count, description)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        "Peraturan Pemerintah Republik Indonesia Nomor 122 Tahun 2015 tentang Sistem Penyediaan Air Minum",
        "PP No. 122/2015",
        "PP",
        "122/2015",
        "PP_Nomor_122_Tahun_2015.pdf",
        "storage/uploads/PP_Nomor_122_Tahun_2015.pdf",
        35,
        len(PP_122_2015_ARTICLES),
        "Pengaturan sistem penyediaan air minum (SPAM) jaringan perpipaan, standar pelayanan, serta hak dan kewajiban pelanggan."
    ))
    doc2_id = cursor.lastrowid

    for art in PP_122_2015_ARTICLES:
        cursor.execute("""
            INSERT INTO articles (doc_id, bab, pasal_number, content, page_start, page_end)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (doc2_id, art["bab"], art["pasal_number"], art["content"], art["page_start"], art["page_end"]))
        art_id = cursor.lastrowid

        cursor.execute("""
            INSERT INTO articles_fts (article_id, doc_id, doc_title, short_title, doc_type, bab, pasal_number, content)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            art_id, doc2_id, 
            "Peraturan Pemerintah Republik Indonesia Nomor 122 Tahun 2015 tentang Sistem Penyediaan Air Minum",
            "PP No. 122/2015", "PP", art["bab"], art["pasal_number"], art["content"]
        ))

    # Document 3: UUD 1945
    cursor.execute("""
        INSERT INTO documents (title, short_title, doc_type, number_year, filename, file_path, page_count, pasal_count, description)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        "Undang-Undang Dasar Negara Republik Indonesia Tahun 1945",
        "UUD 1945",
        "UU",
        "1945",
        "UUD_1945.pdf",
        "storage/uploads/UUD_1945.pdf",
        20,
        len(UUD_1945_ARTICLES),
        "Pasal 33 ayat (3): Penguasaan bumi, air, dan kekayaan alam oleh negara untuk sebesar-besar kemakmuran rakyat."
    ))
    doc3_id = cursor.lastrowid

    for art in UUD_1945_ARTICLES:
        cursor.execute("""
            INSERT INTO articles (doc_id, bab, pasal_number, content, page_start, page_end)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (doc3_id, art["bab"], art["pasal_number"], art["content"], art["page_start"], art["page_end"]))
        art_id = cursor.lastrowid

        cursor.execute("""
            INSERT INTO articles_fts (article_id, doc_id, doc_title, short_title, doc_type, bab, pasal_number, content)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            art_id, doc3_id, 
            "Undang-Undang Dasar Negara Republik Indonesia Tahun 1945",
            "UUD 1945", "UU", art["bab"], art["pasal_number"], art["content"]
        ))

    conn.commit()
    conn.close()
    print("Database seeded with sample laws successfully!")

if __name__ == "__main__":
    seed_database_if_empty()
