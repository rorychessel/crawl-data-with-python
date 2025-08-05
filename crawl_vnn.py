# %%
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys 
from selenium.webdriver.chrome.options import Options 
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC 
from tqdm import tqdm
import pandas as pd
import time 
import random

# %%
ma_tinh_dict = {
    "01": "TP. Hà Nội",
    "03": "TP. Hải Phòng",
    "05": "Hà Giang",
    "06": "Cao Bằng",
    "07": "Lai Châu",
    "08": "Lào Cai",
    "09": "Tuyên Quang",
    "10": "Lạng Sơn",
    "11": "Bắc Kạn",
    "12": "Thái Nguyên",
    "13": "Yên Bái",
    "14": "Sơn La",
    "15": "Phú Thọ",
    "16": "Vĩnh Phúc",
    "17": "Quảng Ninh",
    "18": "Bắc Giang",
    "19": "Bắc Ninh",
    "21": "Hải Dương",
    "22": "Hưng Yên",
    "23": "Hoà Bình",
    "24": "Hà Nam",
    "25": "Nam Định",
    "26": "Thái Bình",
    "27": "Ninh Bình",
    "62": "Điện Biên",
    "28": "Thanh Hoá",
    "29": "Nghệ An",
    "30": "Hà Tĩnh",
    "31": "Quảng Bình",
    "32": "Quảng Trị",
    "33": "TP. Huế",
    "04": "TP. Đà Nẵng",
    "34": "Quảng Nam",
    "35": "Quảng Ngãi",
    "37": "Bình Định",
    "39": "Phú Yên",
    "41": "Khánh Hoà",
    "45": "Ninh Thuận",
    "47": "Bình Thuận",
    "40": "Đắk Lắk",
    "63": "Đắk Nông",
    "38": "Gia Lai",
    "36": "Kon Tum",
    "42": "Lâm Đồng",
    "02": "TP. Hồ Chí Minh",
    "43": "Bình Phước",
    "44": "Bình Dương",
    "48": "Đồng Nai",
    "46": "Tây Ninh",
    "49": "Long An",
    "50": "Đồng Tháp",
    "51": "An Giang",
    "52": "Bà Rịa - Vũng Tàu",
    "53": "Tiền Giang",
    "54": "Kiên Giang",
    "55": "TP. Cần Thơ",
    "56": "Bến Tre",
    "57": "Vĩnh Long",
    "58": "Trà Vinh",
    "59": "Sóc Trăng",
    "60": "Bạc Liêu",
    "61": "Cà Mau",
    "64": "Hậu Giang"
}

# %%
chrome_options = Options()
# chrome_options.add_argument("--headless")  # Run in headless mode
driver = webdriver.Chrome(options=chrome_options)

# %%
driver.get("https://vietnamnet.vn/giao-duc/diem-thi/tra-cuu-diem-thi-tot-nghiep-thpt")

# %%
def tra_cuu_diem_thi(sbd):
    try:
        # nhập sbd vào ô tìm kiếm
        input_box = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CLASS_NAME, "input-search"))
        )
        input_box.clear()
        input_box.send_keys(sbd)

        # nhấn nút tìm kiếm
        button = driver.find_element(By.CLASS_NAME, "btn-submit")
        button.click()

        # đợi kết quả hiển thị
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CLASS_NAME, "resultSearch"))
        )

        # lấy kết quả
        rows = driver.find_elements(By.CSS_SELECTOR, ".resultSearch__right table tbody tr")
        data = {}
        for row in rows:
            cols = row.find_elements(By.TAG_NAME, "td")
            if len(cols) == 2:
                mon = cols[0].text.strip()
                diem = cols[1].text.strip()
                data[mon] = diem
        return {"sbd": sbd, "data": data}
    
    except Exception as e:
        return None

# %%
ket_qua = []

# %%
# duyệt qua tất cả các mã tỉnh
for ma_tinh in range(1, 5):
    ma_tinh_str = f"{ma_tinh:02d}"
    ten_tinh = ma_tinh_dict.get(ma_tinh_str, "Unknown")

    print(f"Đang tra cứu điểm thi cho tỉnh {ten_tinh} (Mã: {ma_tinh_str})")

    for stt in tqdm(range(1, 5), desc=f"Mã tỉnh {ma_tinh_str} - {ten_tinh}"):
        sbd = f"{ma_tinh_str}{stt:06d}"
        print(f"Đang tra cứu SBD: {sbd}")
        kq = tra_cuu_diem_thi(sbd)
        if kq:
            ket_qua.append(kq)
        else:
            print(f"Không tìm thấy kết quả cho SBD {sbd}")
        time.sleep(5)  # Thêm thời gian chờ giữa các lần tra cứu

# %%
data_rows = []
for item in ket_qua:
    sbd = item["sbd"]
    ma_tinh = sbd[:2]
    ten_tinh = ma_tinh_dict.get(ma_tinh, "Unknown")

    row = {
        "SBD": sbd,
        "Tỉnh/TP": ten_tinh
    }
    row.update(item["data"])
    data_rows.append(row)

df = pd.DataFrame(data_rows)
df.head(5)

# %%
df.to_csv("ket_qua_tra_cuu.csv", index=False, encoding='utf-8')


