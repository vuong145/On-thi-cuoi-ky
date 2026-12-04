import json
import os
import random

import streamlit as st
import streamlit.components.v1 as components
from streamlit_local_storage import LocalStorage

st.set_page_config(page_title="Ôn Thi Trắc Nghiệm", page_icon="📚")
st.title("📚 Ôn Thi Trắc Nghiệm")

components.html(
    """
    <script>
    const app = window.parent;
    if (!app.__quizKeyboardShortcutsInstalled) {
      app.__quizKeyboardShortcutsInstalled = true;
      app.document.addEventListener("keydown", (event) => {
        if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
        if (event.target.closest("input:not([type='radio']):not([type='checkbox']), textarea, select, [contenteditable='true'], [role='textbox']")) return;

        const key = event.key.toLowerCase();
        const findButton = (text) => [...app.document.querySelectorAll("button")]
          .find((button) => button.innerText.includes(text) && !button.disabled);

        if (key === "arrowup" || key === "arrowdown") {
          const answerGroup = [...app.document.querySelectorAll("[role='radiogroup']")]
            .find((group) => group.getAttribute("aria-label")?.startsWith("Chọn đáp án của bạn"));
          const answers = [...(answerGroup?.querySelectorAll("label") || [])]
            .filter((option) => {
              const input = option.querySelector("input[type='radio']");
              return input && !input.disabled;
            });
          if (answers.length) {
            const selectedIndex = answers.findIndex(
              (option) => option.querySelector("input[type='radio']").checked
            );
            const direction = key === "arrowdown" ? 1 : -1;
            const nextIndex = selectedIndex < 0
              ? (direction > 0 ? 0 : answers.length - 1)
              : (selectedIndex + direction + answers.length) % answers.length;
            event.preventDefault();
            answers[nextIndex].click();
          }
        } else if (key === "enter") {
          const submit = findButton("Nộp bài");
          if (submit) {
            event.preventDefault();
            submit.click();
          }
        } else if (key === "arrowleft") {
          const previous = findButton("Câu trước");
          if (previous) {
            event.preventDefault();
            previous.click();
          }
        } else if (key === "arrowright") {
          const next = findButton("Câu tiếp theo");
          if (next) {
            event.preventDefault();
            next.click();
          }
        }
      }, true);
    }
    </script>
    """,
    height=0,
)

# Bộ lưu trữ cục bộ trên trình duyệt của người dùng
local_storage = LocalStorage()

# ======================================================================
# 📖 DANH SÁCH MÔN HỌC
# ----------------------------------------------------------------------
# MUỐN THÊM MÔN MỚI, chỉ cần làm 3 bước:
#   1. Tạo thư mục môn học trong repo, ví dụ:  Toan-hoc/
#   2. Bỏ file ngân hàng câu hỏi (JSON, cấu trúc giống triet_data.json)
#      vào thư mục đó, ví dụ:                  Toan-hoc/toan_data.json
#   3. Thêm 1 dòng vào MON_HOC bên dưới, ví dụ:
#        "Toán học": {
#            "thu_muc": "Toan-hoc",
#            "file_json": "toan_data.json",
#        },
# Giao diện sẽ tự động hiện thêm môn đó trong dropdown bên trái.
# ======================================================================
MON_HOC = {
    "Triết học": {
        "thu_muc": "Triet-Hoc",
        "file_json": "triet_data.json",
    },
    "Kinh tế chính trị": {
        "thu_muc": "Kinh-te-chinh-tri",
        "file_json": "ktct_data.json",
    },
}

THU_MUC_SCRIPT = os.path.dirname(os.path.abspath(__file__))
DINH_DANG_ANH = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp")
MON_KTCT = "Kinh tế chính trị"
TAT_CA_CHU_DE = "Tất cả chủ đề"

# ======================================================================
# ẢNH CỔ VŨ & ẢNH CHẾ GIỄU (ảnh, GIF, hoặc video ngắn đều được)
# Trong thư mục anh_co_vu/ có 2 thư mục con:
#   - anh_co_vu/anh_co_vu/     -> ảnh cổ vũ    (đúng 5 câu liên tục -> hiện 1 file)
#   - anh_co_vu/anh_che_gieu/  -> ảnh chế giễu (sai 3 câu liên tục -> hiện 1 file)
# Bỏ file (.png .jpg .jpeg .gif .webp .bmp .mp4 .webm .ogg .mov) vào 2 thư mục đó.
# ======================================================================
THU_MUC_ANH = os.path.join(THU_MUC_SCRIPT, "anh_co_vu")
THU_MUC_ANH_CO_VU = os.path.join(THU_MUC_ANH, "anh_co_vu")
THU_MUC_ANH_CHE_GIEU = os.path.join(THU_MUC_ANH, "anh_che_gieu")
os.makedirs(THU_MUC_ANH_CO_VU, exist_ok=True)
os.makedirs(THU_MUC_ANH_CHE_GIEU, exist_ok=True)

DINH_DANG_VIDEO = (".mp4", ".webm", ".ogg", ".mov")
DINH_DANG_HOP_LE = DINH_DANG_ANH + DINH_DANG_VIDEO

anh_co_vu = sorted(
    ten for ten in os.listdir(THU_MUC_ANH_CO_VU) if ten.lower().endswith(DINH_DANG_HOP_LE)
)
anh_che_gieu = sorted(
    ten for ten in os.listdir(THU_MUC_ANH_CHE_GIEU) if ten.lower().endswith(DINH_DANG_HOP_LE)
)


@st.cache_data
def tai_ngan_hang_cau_hoi(thu_muc, file_json):
    """Đọc ngân hàng câu hỏi của môn đang chọn (thử nhiều đường dẫn cho chắc)."""
    cac_duong_dan = [
        os.path.join(THU_MUC_SCRIPT, thu_muc, file_json),
        os.path.join(THU_MUC_SCRIPT, thu_muc.lower(), file_json),
        os.path.join(THU_MUC_SCRIPT, file_json),
        file_json,
    ]
    for duong_dan in cac_duong_dan:
        try:
            with open(duong_dan, "r", encoding="utf-8") as file:
                return json.load(file)
        except FileNotFoundError:
            continue
    raise FileNotFoundError(f"Không tìm thấy file '{file_json}' của môn '{thu_muc}'.")


def lay_danh_sach_chu_de(ngan_hang_cau_hoi):
    """Lấy danh sách chủ đề hợp lệ (không rỗng)."""
    return sorted({cau.get("chu_de") for cau in ngan_hang_cau_hoi if cau.get("chu_de")})


# ---------------- MENU CHỌN MÔN HỌC (bên trái) ----------------
st.sidebar.header("Môn học")
ten_mon = st.sidebar.selectbox(
    "Chọn môn cần ôn tập:",
    list(MON_HOC.keys()),
    index=list(MON_HOC).index(MON_KTCT),
)
thong_tin_mon = MON_HOC[ten_mon]
st.sidebar.caption(f"📖 Đang ôn: **{ten_mon}**")

# Khóa lưu câu sai RIÊNG cho từng môn (lưu trên trình duyệt của người dùng)
KHOI_CAU_SAI = f"cac_cau_sai_{thong_tin_mon['thu_muc'].lower()}"

cac_cau_sai_da_luu = local_storage.getItem(KHOI_CAU_SAI)

# Chỉ di chuyển dữ liệu từ khóa cũ chung sang môn Triết học.
# Không dùng dữ liệu cũ chung cho các môn mới để tránh trộn câu sai giữa các môn.
if cac_cau_sai_da_luu is None and ten_mon == "Triết học":
    du_lieu_cu = local_storage.getItem("cac_cau_sai")
    if du_lieu_cu is not None:
        cac_cau_sai_da_luu = du_lieu_cu
        local_storage.setItem(KHOI_CAU_SAI, du_lieu_cu)

if cac_cau_sai_da_luu is None:
    cac_cau_sai_da_luu = []
else:
    try:
        cac_cau_sai_da_luu = json.loads(cac_cau_sai_da_luu)
        if not isinstance(cac_cau_sai_da_luu, list):
            cac_cau_sai_da_luu = []
    except (json.JSONDecodeError, TypeError):
        # Dữ liệu lưu cũ bị hỏng không được làm app sập.
        cac_cau_sai_da_luu = []

# ---------------- MENU CHỌN CHẾ ĐỘ HỌC (bên trái) ----------------
st.sidebar.header("Chế độ học")
st.sidebar.caption("Phím tắt: ↑/↓ chọn đáp án · Enter nộp bài · ←/→ chuyển câu")
che_do = st.sidebar.radio(
    "Bạn muốn làm gì?",
    ["Thi thử vô tận", "Thi thử 50 câu", "Luyện lại câu sai"],
    format_func=lambda che_do: (
        f"Luyện lại câu sai ({len(cac_cau_sai_da_luu)} câu)"
        if che_do == "Luyện lại câu sai"
        else che_do
    ),
    key="che_do_radio_v2",
)

# Tải ngân hàng câu hỏi của môn đang chọn
try:
    ngan_hang = tai_ngan_hang_cau_hoi(thong_tin_mon["thu_muc"], thong_tin_mon["file_json"])
except FileNotFoundError as loi:
    st.error(str(loi))
    st.info("Hãy kiểm tra lại mục MON_HOC ở đầu file web_on_tap.py.")
    st.stop()

chu_de_hien_tai = None
ngan_hang_thi_vo_tan = ngan_hang
if ten_mon == MON_KTCT and "Luyện lại câu sai" not in che_do:
    cac_chu_de = lay_danh_sach_chu_de(ngan_hang)
    cac_lua_chon_chu_de = [TAT_CA_CHU_DE] + cac_chu_de if cac_chu_de else [TAT_CA_CHU_DE]
    if st.session_state.get("chu_de_ktct") not in cac_lua_chon_chu_de:
        st.session_state.chu_de_ktct = TAT_CA_CHU_DE

    chu_de_hien_tai = st.sidebar.selectbox(
        "Chọn chương KTCT:",
        cac_lua_chon_chu_de,
        key="chu_de_ktct",
    )

    if chu_de_hien_tai != TAT_CA_CHU_DE:
        ngan_hang_thi_vo_tan = [
            cau for cau in ngan_hang
            if cau.get("chu_de") == chu_de_hien_tai
        ]


def tao_de_moi():
    """Xáo lại bộ đề của chế độ hiện tại và quay về câu đầu tiên."""
    if "50 câu" in che_do:
        st.session_state.danh_sach_cau = random.sample(ngan_hang_thi_vo_tan, min(50, len(ngan_hang_thi_vo_tan)))
    elif "vô tận" in che_do:
        st.session_state.danh_sach_cau = random.sample(ngan_hang_thi_vo_tan, len(ngan_hang_thi_vo_tan))
    else:
        st.session_state.danh_sach_cau = random.sample(cac_cau_sai_da_luu, len(cac_cau_sai_da_luu))
    st.session_state.chi_so_cau = 0
    # Lưu câu trả lời theo từng câu: chỉ số câu -> {"chon": "A", "dung": True/False}
    st.session_state.cac_cau_da_tra_loi = {}
    st.session_state.chuoi_dung_lien_tiep = 0
    st.session_state.chuoi_sai_lien_tiep = 0
    st.session_state.anh_co_vu_hien_tai = None
    st.session_state.anh_che_gieu_hien_tai = None


def tinh_diem():
    """Số câu đã trả lời ĐÚNG trong lượt hiện tại."""
    return sum(1 for tt in st.session_state.cac_cau_da_tra_loi.values() if tt["dung"])


# Reset toàn bộ khi: lần đầu chạy, ĐỔI MÔN hoặc ĐỔI CHẾ ĐỘ
if ("mon_cu" not in st.session_state or st.session_state.mon_cu != ten_mon
        or "che_do_cu" not in st.session_state or st.session_state.che_do_cu != che_do
        or "chu_de_cu" not in st.session_state or st.session_state.chu_de_cu != chu_de_hien_tai):
    st.session_state.mon_cu = ten_mon
    st.session_state.che_do_cu = che_do
    st.session_state.chu_de_cu = chu_de_hien_tai
    tao_de_moi()

danh_sach_cau = st.session_state.danh_sach_cau

if not danh_sach_cau:
    if "Luyện lại câu sai" in che_do:
        st.info("Hiện tại bạn chưa có câu nào bị sai! Hãy chọn chế độ Thi thử bộ đề chung bên menu trái.")
    elif ten_mon == MON_KTCT and chu_de_hien_tai not in (None, TAT_CA_CHU_DE):
        st.info("Chủ đề này hiện chưa có câu hỏi. Hãy chọn chủ đề khác hoặc 'Tất cả chủ đề'.")
    else:
        st.info("Hiện chưa có câu hỏi cho lựa chọn hiện tại.")
else:
    if st.session_state.chi_so_cau >= len(danh_sach_cau):
        # ---------------- MÀN HÌNH HOÀN THÀNH ----------------
        diem = tinh_diem()
        if "50 câu" in che_do:
            st.balloons()
            st.success("🎉 Bạn đã hoàn thành đề 50 câu!")
            st.metric("Điểm số", f"{diem}/{len(danh_sach_cau)}")
            st.metric("Tỷ lệ đúng", f"{diem / len(danh_sach_cau) * 100:.1f}%")
        else:
            st.success("🎉 Bạn đã hoàn thành lượt câu hỏi này!")

        cot_1, cot_2 = st.columns(2)
        with cot_1:
            if st.button("🔄 Làm lại từ đầu"):
                tao_de_moi()
                st.rerun()
        with cot_2:
            if st.button("⬅️ Quay lại rà soát các câu"):
                st.session_state.chi_so_cau = len(danh_sach_cau) - 1
                st.rerun()
    else:
        chi_so = st.session_state.chi_so_cau
        cau_hien_tai = danh_sach_cau[chi_so]
        thong_tin = st.session_state.cac_cau_da_tra_loi.get(chi_so)
        da_tra_loi = thong_tin is not None  # câu này đã nộp bài chưa?

        if "50 câu" in che_do:
            st.progress((chi_so + 1) / len(danh_sach_cau))
            st.caption(f"Câu {chi_so + 1}/{len(danh_sach_cau)}")

        # ----- Cột trái: phần làm bài | Cột phải: ảnh cổ vũ -----
        cot_cau_hoi, cot_anh_co_vu = st.columns([3, 1])

        with cot_cau_hoi:
            st.subheader(f"Câu {chi_so + 1}: {cau_hien_tai['cau_hoi']}")
            cac_lua_chon = [f"{k}. {v}" for k, v in cau_hien_tai["phuong_an"].items()]

            # Nếu câu này đã trả lời rồi thì hiển thị lại đáp án đã chọn
            radio_index = None
            if da_tra_loi:
                ky_tu_da_chon = thong_tin["chon"]
                radio_index = next(
                    (i for i, lua_chon in enumerate(cac_lua_chon)
                     if lua_chon.startswith(f"{ky_tu_da_chon}.")),
                    None,
                )

            chon_lua = st.radio(
                "Chọn đáp án của bạn:",
                cac_lua_chon,
                index=radio_index,
                disabled=da_tra_loi,
            )

            # ---------- NỘP BÀI ----------
            if not da_tra_loi:
                if st.button("Nộp bài"):
                    if chon_lua is not None:
                        dap_an_user = chon_lua[0]
                        dung = dap_an_user == cau_hien_tai["dap_an_dung"]
                        st.session_state.cac_cau_da_tra_loi[chi_so] = {
                            "chon": dap_an_user,
                            "dung": dung,
                        }

                        if dung:
                            st.session_state.chuoi_dung_lien_tiep += 1
                            st.session_state.chuoi_sai_lien_tiep = 0
                            st.session_state.anh_che_gieu_hien_tai = None  # trả lời đúng thì bỏ ảnh chế giễu
                            # Đúng 5 câu liên tục -> hiện 1 ảnh cổ vũ ngẫu nhiên
                            if st.session_state.chuoi_dung_lien_tiep >= 5:
                                if anh_co_vu:
                                    ten_anh = random.choice(anh_co_vu)
                                    st.session_state.anh_co_vu_hien_tai = os.path.join(THU_MUC_ANH_CO_VU, ten_anh)
                                st.session_state.chuoi_dung_lien_tiep = 0
                            # Luyện câu sai: làm đúng thì xóa câu đó khỏi danh sách sai
                            if "Luyện lại câu sai" in che_do and cau_hien_tai in cac_cau_sai_da_luu:
                                cac_cau_sai_da_luu.remove(cau_hien_tai)
                                local_storage.setItem(KHOI_CAU_SAI, json.dumps(cac_cau_sai_da_luu))
                        else:
                            st.session_state.chuoi_dung_lien_tiep = 0
                            st.session_state.chuoi_sai_lien_tiep += 1
                            st.session_state.anh_co_vu_hien_tai = None  # trả lời sai thì bỏ ảnh cổ vũ
                            # Sai 3 câu liên tục -> hiện 1 ảnh chế giễu ngẫu nhiên
                            if st.session_state.chuoi_sai_lien_tiep >= 3:
                                if anh_che_gieu:
                                    ten_anh = random.choice(anh_che_gieu)
                                    st.session_state.anh_che_gieu_hien_tai = os.path.join(THU_MUC_ANH_CHE_GIEU, ten_anh)
                                st.session_state.chuoi_sai_lien_tiep = 0
                            # Thi thử: làm sai thì thêm câu đó vào danh sách câu sai
                            if "Luyện lại câu sai" not in che_do and cau_hien_tai not in cac_cau_sai_da_luu:
                                cac_cau_sai_da_luu.append(cau_hien_tai)
                                local_storage.setItem(KHOI_CAU_SAI, json.dumps(cac_cau_sai_da_luu))

                        st.rerun()
                    else:
                        st.warning("Vui lòng chọn một đáp án trước khi nộp bài!")

            # ---------- KẾT QUẢ SAU KHI ĐÃ NỘP ----------
            if da_tra_loi:
                if thong_tin["dung"]:
                    st.success("✓ Chính xác!")
                else:
                    st.error(f"✘ Sai rồi! Đáp án đúng là: {cau_hien_tai['dap_an_dung']}")
                st.info(f"**Giải thích:** {cau_hien_tai['giai_thich']}")

                if "50 câu" in che_do:
                    diem = tinh_diem()
                    st.metric("Điểm hiện tại", f"{diem}/{len(st.session_state.cac_cau_da_tra_loi)}")

            # ---------- ĐIỀU HƯỚNG: quay lại / tới mọi câu (đã làm hay chưa) ----------
            st.write("---")
            cot_nav_1, cot_nav_2, cot_nav_3 = st.columns(3)
            with cot_nav_1:
                nut_cau_truoc = st.button("⬅️ Câu trước", disabled=(chi_so == 0))
            with cot_nav_2:
                nut_cau_tiep = st.button("➡️ Câu tiếp theo")
            with cot_nav_3:
                nut_xao_bai = st.button("🔄 Xáo bài mới")

            if nut_cau_truoc:
                # Ảnh bất ngờ (cổ vũ/chế giễu) chỉ hiện ngay sau khi đạt chuỗi
                # (5 đúng / 3 sai); bấm sang câu khác là mất, phải đạt chuỗi tiếp theo mới hiện lại.
                st.session_state.anh_co_vu_hien_tai = None
                st.session_state.anh_che_gieu_hien_tai = None
                st.session_state.chi_so_cau = chi_so - 1
                st.rerun()
            if nut_cau_tiep:
                # Ở câu cuối, bấm tiếp sẽ sang màn hình hoàn thành (có nút quay lại rà soát)
                st.session_state.anh_co_vu_hien_tai = None
                st.session_state.anh_che_gieu_hien_tai = None
                st.session_state.chi_so_cau = chi_so + 1
                st.rerun()
            if nut_xao_bai:
                tao_de_moi()
                st.rerun()

        # ----- Cột phải: ảnh/video bất ngờ (cổ vũ hoặc chế giễu), không kèm chữ -----
        with cot_anh_co_vu:
            anh_bat_ngo = (
                st.session_state.anh_co_vu_hien_tai
                or st.session_state.anh_che_gieu_hien_tai
            )
            if anh_bat_ngo:
                if anh_bat_ngo.lower().endswith(DINH_DANG_VIDEO):
                    st.video(anh_bat_ngo, autoplay=True, loop=True)
                else:
                    st.image(
                        anh_bat_ngo,
                        width="stretch",
                    )
