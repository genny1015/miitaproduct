import os
import re
import time
from datetime import datetime
from urllib.parse import urljoin, urlparse
from zoneinfo import ZoneInfo
import requests

# ================= 1. 環境變數 =================
GEMINI_API_KEY = os.environ["GEMINI_API_KEY"].strip()
THREADS_USER_ID = os.environ["THREADS_USER_ID"].strip()
THREADS_ACCESS_TOKEN = os.environ["THREADS_ACCESS_TOKEN"].strip()

# IG 雙平台同步設定（在 GitHub Secrets 填入這兩個值就會自動同步發 @miita.tw）
IG_USER_ID = os.environ.get("IG_USER_ID", "").strip()
META_ACCESS_TOKEN = os.environ.get("META_ACCESS_TOKEN", "").strip()

WEEKDAY_NAMES = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"]

# ================= 2. 商品資料庫（自動從官網商品頁抓圖） =================
PRODUCT_CATALOG = {
    "protective_sale": {
        "name": "MiiTA 醫創達 透氣拋棄式隔離衣／防護衣",
        "base_url": "https://miitamed.com/shop/protective-sale/",
        "url": "https://miitamed.com/shop/protective-sale/?utm_source=social_auto&utm_medium=ai_post&utm_campaign=protective_sale",
        "fallback_images": [],
        "selling_points": [
            "輕量高透氣防潑水不織布，久穿不悶熱",
            "阻隔飛沫、粉塵與液體噴濺，穿脫順手好活動",
            "單件獨立包裝衛生好攜帶，現貨優惠供應（個人備用／企業診所採購皆可）",
        ],
        "angles": [
            "進出醫院陪病、看診或長照機構探視，多穿一件輕量透氣隔離衣隔絕飛沫與接觸風險",
            "搭長途飛機或密閉大眾運輸最怕交叉感染，單件獨立包裝放隨身包不佔位，用完即丟方便衛生",
            "傳統塑膠防護衣悶熱到像穿雨衣、流滿身汗，改穿高透氣不織布隔離衣，久穿依然乾爽好活動",
        ],
        "role_prompt": "你是一位台灣醫療照護與機能服飾品牌行銷企劃，請為「MiiTA 醫創達 透氣拋棄式隔離衣／防護衣」寫一篇能讓人想滑動看圖並點擊下單或詢價的社群輪播貼文。",
        "opening_rule": "1. 開頭第一句直接戳中「陪病、搭機怕感染」或「傳統防護衣悶熱不透氣」的痛點，吸引人停下來看。",
        "middle_rule": "2. 中間自然帶出 MiiTA 隔離衣／防護衣「透氣不悶汗、防潑水阻隔、好穿脫」的優勢，用詞務實合規，絕不誇大醫療療效（勿寫 100% 殺菌或完全防病毒）。",
        "fallback_copies": [
            "進出醫院陪病或搭機出國，穿防護衣最怕悶熱像洗三溫暖嗎？「MiiTA 醫創達 透氣拋棄式隔離衣」採用輕量高透氣防潑水不織布，阻隔飛沫與粉塵同時保持乾爽不悶汗！彈性袖口好穿脫，單件獨立包裝放包包超方便，往左滑看細節，限時優惠中 👉 {url} #MiiTA醫創達 #透氣隔離衣",
            "醫院探病、長照照護或工作防護，你需要多一層安心屏障！「MiiTA 透氣隔離衣／防護衣」兼顧高防護力與透氣舒適度，不悶熱、不卡手，用完即丟衛生無負擔。現貨優惠供應中，個人居家備用或單位批量採購都適合，立即逛逛 👉 {url} #MiiTA隔離衣 #防護衣推薦",
        ],
    },
    "heartwear": {
        "name": "MiiTA 醫創達 遠紅外線熱感衣",
        "base_url": "https://miitamed.com/shop/heartwear/",
        "url": "https://miitamed.com/shop/heartwear/?utm_source=social_auto&utm_medium=ai_post&utm_campaign=heartwear",
        "fallback_images": [
            "https://drive.google.com/uc?export=view&id=1CJFvzI9QGJ2EQ-gQXrjaSaiVwKO5F415",
            "https://drive.google.com/uc?export=view&id=1RaB0De8Ukb8mFm3yjBLzcz3VoLKgxXSS",
            "https://drive.google.com/uc?export=view&id=1nsx3f-hN0OZUB_xo_OlurTMD9s4wwcUN",
        ],
        "selling_points": [
            "遠紅外線熱感布料，溫和蓄熱不悶汗",
            "台灣製造、男女同款",
            "日常穿搭＋夜間睡眠兩用",
        ],
        "angles": [
            "晚上蓋厚被子還是手腳冰冷，直接把遠紅外線熱感衣當暖睡衣穿，不靠厚重堆疊也能一夜好眠",
            "台灣早晚溫差大，早上出門防寒、進辦公室脫外套依然輕薄俐落不臃腫",
            "一件抵兩件：白天是隱形發熱打底衣，晚上直接當居家放鬆睡眠衣",
            "台灣製造、男女同款，幫另一半或怕冷的家人長輩一起準備，親膚無負擔",
        ],
        "role_prompt": "你是一位台灣機能服飾品牌行銷企劃，請為「MiiTA 醫創達 遠紅外線熱感衣」寫一篇能讓人想直接點擊下單的社群輪播貼文。",
        "opening_rule": "1. 開頭第一句直接戳中怕冷或睡不好的痛點（吸引人停下來看）。",
        "middle_rule": "2. 中間自然帶出這件「遠紅外線熱感衣」為什麼跟一般發熱衣不同（白天打底、晚上可直接當睡衣）。",
        "fallback_copies": [
            "晚上蓋厚被子還是手腳冰冷到睡不著嗎？試試把「MiiTA 遠紅外線熱感衣」直接當暖睡衣穿！台灣製造遠紅外線機能布料，溫和蓄熱、透氣不悶汗，白天當百搭發熱打底、晚上直接穿著睡，一件抵兩件超實穿。男女同款，現在就替自己與家人準備 👉 {url} #MiiTA遠紅外線熱感衣 #台灣製造",
            "台灣早晚溫差大，穿太厚進室內又悶熱？這件「MiiTA 遠紅外線熱感衣」輕薄親膚不臃腫，靠遠紅外線溫和蓄熱保暖，白天當打底衣俐落有型，回家直接當居家睡眠衣超放鬆！男女同款台灣製造，立即逛逛 👉 {url} #MiiTA遠紅外線熱感衣 #暖睡衣推薦",
        ],
    },
    "miita_leg_bag": {
        "name": "MiiTA 醫創達 隱藏式腿帶",
        "base_url": "https://miitamed.com/shop/miita-leg-bag/",
        "url": "https://miitamed.com/shop/miita-leg-bag/?utm_source=social_auto&utm_medium=ai_post&utm_campaign=miita_leg_bag",
        "fallback_images": [],
        "selling_points": [
            "貼合腿部曲線固定，穩固服貼不易滑落",
            "親膚透氣彈性材質，長時間配戴不勒腿、不悶熱",
            "隱藏式收納設計，外出散步、復健或日常活動更自在有尊嚴",
        ],
        "angles": [
            "術後或導尿管照護期間想出門散步、看診，不用再提著袋子尷尬遮掩，隱密固定在褲管內更自在",
            "一般固定帶容易滑落或勒出紅印，改用親膚高彈力隱藏式腿帶，穩固承重又透氣不悶汗",
            "減輕照顧者與使用者的心理負擔，穿脫調整簡單順手，讓日常外出與復健更有尊嚴",
        ],
        "role_prompt": "你是一位溫暖專業的台灣銀髮與術後照護品牌企劃，請為「MiiTA 醫創達 隱藏式腿帶」寫一篇貼心、尊重使用者尊嚴且能讓人想了解購買的社群輪播貼文。",
        "opening_rule": "1. 開頭用同理心點出導尿管照護者在「外出散步、就醫」時怕被看見、怕管線拉扯或滑落的不便。",
        "middle_rule": "2. 中間自然介紹「MiiTA 隱藏式腿帶」如何穩固貼合、親膚透氣且能完美隱藏於褲管內，兼顧安全與生活尊嚴。",
        "fallback_copies": [
            "導尿管照護期間想出門散步或回診，總要提著袋子遮遮掩掩、又怕走路滑落拉扯嗎？「MiiTA 隱藏式腿帶」採用親膚高彈力透氣布料，穩固服貼不勒腿，輕鬆隱藏在長褲內，讓長輩與術後朋友外出活動更有尊嚴與安全感 👉 {url} #MiiTA醫創達 #隱藏式腿帶",
            "細節貼心一點，照護就輕鬆很多！「MiiTA 醫創達 隱藏式腿帶」專為舒適固定設計，透氣不悶汗、穿脫調整好上手，有效減少晃動拉扯感，日常居家與外出就醫都安心。點進來看看完整尺寸與細節 👉 {url} #術後照護 #銀髮照護好物",
        ],
    },
    "unipant": {
        "name": "MiiTA 醫創達 隱藏式尿袋褲",
        "base_url": "https://miitamed.com/shop/unipant/",
        "url": "https://miitamed.com/shop/unipant/?utm_source=social_auto&utm_medium=ai_post&utm_campaign=unipant",
        "fallback_images": [],
        "selling_points": [
            "專屬隱藏式內袋設計，完整收納引流袋，外觀就像一般休閒長褲",
            "貼心開口與管線固定動線，照護者觀察、排空與清潔更省力",
            "舒適親膚布料與寬鬆剪裁，居家休養、復健散步、醫院回診都能體面出門",
        ],
        "angles": [
            "長輩或術後家人因為帶著尿袋不敢出門見親友？穿上外觀如一般休閒褲的隱藏式尿袋褲，找回出門自信",
            "照顧者每天協助整理管線與排空好費力，專屬隱藏內袋＋順手開口設計，照護更安全省心",
            "醫院回診、復健訓練或公園散步，不用再拿外套或毛巾遮擋，一件褲子直接解決收納與體面需求",
        ],
        "role_prompt": "你是一位溫暖專業的台灣照護服飾品牌企劃，請為「MiiTA 醫創達 隱藏式尿袋褲」寫一篇有溫度、尊重長輩與病友尊嚴的社群輪播貼文。",
        "opening_rule": "1. 開頭點出許多術後病友或長輩因為掛著尿袋，覺得尷尬而足不出戶的心境。",
        "middle_rule": "2. 中間自然介紹「MiiTA 隱藏式尿袋褲」外觀像一般休閒長褲、內建專屬收納與排空動線，讓使用者體面出門、照顧者也更省力。",
        "fallback_copies": [
            "許多術後朋友或長輩因為掛著引流袋，總覺得尷尬而不敢出門散步嗎？「MiiTA 隱藏式尿袋褲」外觀就像一般舒適休閒褲，內建專屬隱藏收納空間與順手開口，不拉扯、不外露，讓家人體面安心走出戶外 👉 {url} #MiiTA醫創達 #隱藏式尿袋褲",
            "照顧家人，從一件貼心的褲子開始。「MiiTA 醫創達 隱藏式尿袋褲」兼顧穿著舒適與照護便利，管線妥善固定不晃動，排空觀察也順手，無論醫院回診或日常居家休養都更自在有尊嚴 👉 {url} #照護服飾 #術後照護",
        ],
    },
    "scs_304_2": {
        "name": "咖啡職人晃行產品 TCS-22 純鈦杯測匙",
        "base_url": "https://miitamed.com/shop/scs-304-2/",
        "url": "https://miitamed.com/shop/scs-304-2/?utm_source=social_auto&utm_medium=ai_post&utm_campaign=scs_304_2",
        "fallback_images": [],
        "selling_points": [
            "純鈦材質打造，無金屬異味、耐酸鹼不生鏽，完整還原精品咖啡原始風味",
            "極致輕量化手感搭配符合杯測工學的匙面弧度，撈渣、啜吸順手精準",
            "耐用好清洗、不易殘留咖啡油脂氣味，烘豆師、咖啡師與手沖玩家必備",
        ],
        "angles": [
            "杯測精品豆最怕湯匙帶出淡淡鐵鏽或金屬味干擾風味判斷，換成純鈦杯測匙，只留最純粹的咖啡香",
            "連續杯測十幾支豆子手腕容易痠？純鈦材質輕盈順手、匙面弧度好啜吸，職人與咖啡玩家用過就回不去",
            "週日慢下來好好喝杯咖啡！替自己的咖啡器材升級一支耐用、無異味的 TCS-22 純鈦杯測匙",
        ],
        "role_prompt": "你是一位懂精品咖啡器材的質感生活企劃，請為「咖啡職人晃行產品 TCS-22 純鈦杯測匙」寫一篇有品味、能打動咖啡師與手沖愛好者的社群輪播貼文。",
        "opening_rule": "1. 開頭從「品飲精品咖啡最怕金屬味干擾風味」或「週日享受純粹手沖／杯測時光」切入。",
        "middle_rule": "2. 中間自然帶出「TCS-22 純鈦杯測匙」純鈦無異味、輕量順手、耐酸鹼好保養的職人級細節。",
        "fallback_copies": [
            "品飲精品咖啡時，你是否也曾在意一般金屬湯匙帶來的微妙鐵味？「咖啡職人晃行 TCS-22 純鈦杯測匙」以純鈦材質打造，無金屬異味、耐酸鹼不殘留氣味，完美呈現每一支豆子最真實的風味層次，手感輕盈順手，咖啡迷必收 👉 {url} #純鈦杯測匙 #精品咖啡",
            "週日咖啡時光，用更純粹的器具對待好豆子 ☕「TCS-22 純鈦杯測匙」兼具極致輕量化手感與精準啜吸弧度，純鈦材質穩定無異味、清洗保養超輕鬆，無論專業杯測或居家手沖試味都超順手 👉 {url} #杯測匙 #咖啡器具",
        ],
    },
}

# ================= 3. 一週七天排程對照表 =================
# 0=星期一, 1=星期二, 2=星期三, 3=星期四, 4=星期五, 5=星期六, 6=星期日
WEEKDAY_SCHEDULE = {
    0: "protective_sale",  # 星期一：隔離衣／防護衣
    1: "heartwear",        # 星期二：遠紅外線熱感衣
    2: "miita_leg_bag",    # 星期三：隱藏式腿帶
    3: "heartwear",        # 星期四：遠紅外線熱感衣
    4: "unipant",          # 星期五：隱藏式尿袋褲
    5: "miita_leg_bag",    # 星期六：隱藏式腿帶
    6: "scs_304_2",        # 星期日：咖啡職人晃行產品 TCS-22 純鈦杯測匙
}


def get_today_product() -> dict:
    """依台灣時間的星期幾取得對應商品；支援 FORCE_WEEKDAY (0~6) 手動測試指定星期。"""
    now_tw = datetime.now(ZoneInfo("Asia/Taipei"))
    force_day = os.environ.get("FORCE_WEEKDAY", "").strip()
    weekday = int(force_day) if force_day != "" else now_tw.weekday()

    product_key = WEEKDAY_SCHEDULE[weekday]
    product = PRODUCT_CATALOG[product_key]
    day_label = WEEKDAY_NAMES[weekday]
    print(f"🗓️ 台灣時間：{now_tw:%Y-%m-%d %H:%M}（{day_label}）→ 今日主打商品：{product['name']}", flush=True)
    return product


# ================= 4. 自動從 miitamed.com 商品網頁抓取高解析度圖片 =================
def fetch_product_images_from_web(page_url: str, fallback_images: list[str] | None = None) -> list[str]:
    """自動抓取 WooCommerce 商品頁的主圖與商品圖庫原圖（最多 10 張供輪播）。"""
    print(f"🌐 正在從商品網頁自動抓取圖片：{page_url}", flush=True)
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
    }
    try:
        resp = requests.get(page_url, headers=headers, timeout=25)
        resp.raise_for_status()
        html = resp.text

        raw_urls: list[str] = []

        # 1. 優先抓取 og:image 作為首圖封面
        og_match = re.search(
            r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)["\']',
            html,
            re.IGNORECASE,
        )
        if not og_match:
            og_match = re.search(
                r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image["\']',
                html,
                re.IGNORECASE,
            )
        if og_match:
            raw_urls.append(og_match.group(1))

        # 2. 抓取 WooCommerce 商品圖庫 (data-large_image 或圖庫 <a> 連結的高解析度原圖)
        gallery_blocks = re.findall(
            r'<div[^>]+class=["\'][^"\']*woocommerce-product-gallery__image[^"\']*["\'][^>]*>(.*?)</div>',
            html,
            re.IGNORECASE | re.DOTALL,
        )
        for block in gallery_blocks:
            large_m = re.search(r'data-large_image=["\']([^"\']+)["\']', block, re.IGNORECASE)
            if large_m:
                raw_urls.append(large_m.group(1))
                continue
            href_m = re.search(r'<a[^>]+href=["\']([^"\']+)["\']', block, re.IGNORECASE)
            if href_m:
                raw_urls.append(href_m.group(1))

        # 3. 若版型無標準 gallery class，補抓 wp-content/uploads 內的商品原圖（排除網站 logo 與縮圖）
        if len(raw_urls) < 2:
            upload_urls = re.findall(
                r'https?://[^"\'\s>]+/wp-content/uploads/[^"\'\s>]+\.(?:jpg|jpeg|png|webp)',
                html,
                re.IGNORECASE,
            )
            raw_urls.extend(upload_urls)

        # 清理、去重並轉換為高解析原圖網址
        clean_urls: list[str] = []
        seen_bases: set[str] = set()
        for u in raw_urls:
            full_url = urljoin(page_url, u.strip())
            lower_u = full_url.lower()
            # 排除明顯是 Logo、圖示、小尺寸縮圖 (-100x100, -150x150, -300x300)
            if any(skip in lower_u for skip in ["logo", "icon", "cropped-", "placeholder", "avatar"]):
                continue
            if re.search(r'-(?:100|150|300|324|416)x\d+\.(?:jpg|jpeg|png|webp)$', lower_u):
                continue

            # 去除尺寸後綴以判斷是否為同一張圖的重複檔
            base_key = re.sub(r'-\d+x\d+(?=\.(?:jpg|jpeg|png|webp)$)', '', urlparse(full_url).path.lower())
            if base_key in seen_bases:
                continue
            seen_bases.add(base_key)
            clean_urls.append(full_url)

        if clean_urls:
            print(f"✅ 成功從網頁抓到 {len(clean_urls)} 張商品圖：{clean_urls[:10]}", flush=True)
            return clean_urls[:10]

    except Exception as e:
        print(f"⚠️ 網頁抓圖異常：{e}", flush=True)

    if fallback_images:
        print(f"ℹ️ 改用備援圖片清單（{len(fallback_images)} 張）", flush=True)
        return fallback_images

    raise RuntimeError(f"❌ 無法從 {page_url} 取得任何商品圖片，且未設定備援圖片")


# ================= 5. 取得可用 Flash 模型清單 =================
def get_flash_models() -> list[str]:
    models = ["gemini-3.8-flash", "gemini-3.5-flash"]
    try:
        r = requests.get(
            f"https://generativelanguage.googleapis.com/v1beta/models?key={GEMINI_API_KEY}",
            timeout=15
        ).json()
        for m in r.get("models", []):
            name = m.get("name", "").replace("models/", "")
            methods = m.get("supportedGenerationMethods", [])
            if "generateContent" in methods and "flash" in name and "lite" not in name and "tts" not in name and "image" not in name:
                if name not in models:
                    models.append(name)
    except Exception as e:
        print(f"⚠️ 取得模型清單略過：{e}", flush=True)
    return models


# ================= 6. 免費 Gemini API 自動寫高轉換文案 =================
def generate_promo_copy(product: dict) -> str:
    now_tw = datetime.now(ZoneInfo("Asia/Taipei"))
    _, iso_week, iso_weekday = now_tw.isocalendar()
    angles = product["angles"]
    angle = angles[(iso_week + iso_weekday) % len(angles)]
    points_text = "\n".join(f"- {p}" for p in product["selling_points"])

    prompt = f"""
{product["role_prompt"]}

【本次主打切角】：{angle}
【產品核心賣點】：
{points_text}

【撰寫規則】：
{product["opening_rule"]}
{product["middle_rule"]}
3. 結尾放上明確行動呼籲與商品網址：{product["url"]}
4. 字數控制在 130~180 字，台灣自然口語、有說服力，文末加 2 個相關 hashtag 即可。不要輸出任何前言或標題，直接給貼文內容。
"""
    for model in get_flash_models():
        print(f"⏳ 正在呼叫 Gemini ({model})...", flush=True)
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={GEMINI_API_KEY}"
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"thinkingConfig": {"thinkingBudget": 0}}
        }
        try:
            resp = requests.post(url, json=payload, timeout=60).json()
        except Exception as e:
            print(f"⚠️ {model} 連線異常：{e}", flush=True)
            continue

        if "candidates" in resp:
            print(f"✅ 文案生成成功（{model}）", flush=True)
            return resp["candidates"][0]["content"]["parts"][0]["text"].strip()
        print(f"⚠️ {model} 略過：{resp.get('error', {}).get('message', resp)}", flush=True)

    print("ℹ️ Gemini 暫時忙碌，啟用高轉換備用文案確保準時發文。", flush=True)
    fallback = product["fallback_copies"][(iso_week + iso_weekday) % len(product["fallback_copies"])]
    return fallback.format(url=product["url"])


# ================= 7. 自動發布多圖輪播到 Threads =================
def wait_threads_container(creation_id: str, max_wait: int = 40):
    status_url = f"https://graph.threads.net/v1.0/{creation_id}"
    for sec in range(0, max_wait, 4):
        time.sleep(4)
        res = requests.get(
            status_url,
            params={"fields": "status,error_message", "access_token": THREADS_ACCESS_TOKEN},
            timeout=20
        ).json()
        status = res.get("status")
        print(f"⏳ Threads 容器處理狀態 ({sec + 4}s)：{status}", flush=True)
        if status == "FINISHED":
            return
        if status == "ERROR":
            raise RuntimeError(f"❌ Threads 處理失敗：{res}")
    raise RuntimeError("❌ Threads 處理超過 40 秒未完成")


def post_to_threads(text: str, image_urls: list[str]):
    create_url = f"https://graph.threads.net/v1.0/{THREADS_USER_ID}/threads"
    imgs = image_urls[:10]

    if len(imgs) >= 2:
        print(f"⏳ [Threads] 正在建立 {len(imgs)} 張輪播子容器...", flush=True)
        children_ids = []
        for idx, url in enumerate(imgs, 1):
            item_res = requests.post(
                create_url,
                data={
                    "media_type": "IMAGE",
                    "image_url": url,
                    "is_carousel_item": "true",
                    "access_token": THREADS_ACCESS_TOKEN
                },
                timeout=30
            ).json()
            item_id = item_res.get("id")
            if not item_id:
                raise RuntimeError(f"❌ [Threads] 第 {idx} 張子圖建立失敗：{item_res}")
            wait_threads_container(item_id, max_wait=40)
            children_ids.append(item_id)

        print("⏳ [Threads] 正在打包輪播主貼文...", flush=True)
        create_res = requests.post(
            create_url,
            data={
                "media_type": "CAROUSEL",
                "children": ",".join(children_ids),
                "text": text,
                "access_token": THREADS_ACCESS_TOKEN
            },
            timeout=30
        ).json()
    else:
        print(f"⏳ [Threads] 正在建立單圖容器：{imgs[0]}", flush=True)
        create_res = requests.post(
            create_url,
            data={
                "media_type": "IMAGE",
                "image_url": imgs[0],
                "text": text,
                "access_token": THREADS_ACCESS_TOKEN
            },
            timeout=30
        ).json()

    creation_id = create_res.get("id")
    if not creation_id:
        raise RuntimeError(f"❌ [Threads] 建立貼文失敗：{create_res}")

    wait_threads_container(creation_id, max_wait=40)

    pub_url = f"https://graph.threads.net/v1.0/{THREADS_USER_ID}/threads_publish"
    pub_res = requests.post(
        pub_url,
        data={"creation_id": creation_id, "access_token": THREADS_ACCESS_TOKEN},
        timeout=30
    ).json()
    if "id" not in pub_res:
        raise RuntimeError(f"❌ [Threads] 發布失敗：{pub_res}")
    print(f"✅ [Threads] 自動發文成功：{pub_res}", flush=True)


# ================= 8. 同步發布多圖輪播到 IG（@miita.tw） =================
def wait_ig_container(creation_id: str, max_wait: int = 40):
    status_url = f"https://graph.facebook.com/v21.0/{creation_id}"
    for sec in range(0, max_wait, 4):
        time.sleep(4)
        res = requests.get(
            status_url,
            params={"fields": "status_code,status", "access_token": META_ACCESS_TOKEN},
            timeout=20
        ).json()
        status = res.get("status_code") or res.get("status")
        print(f"⏳ IG 容器處理狀態 ({sec + 4}s)：{status}", flush=True)
        if status == "FINISHED":
            return
        if status == "ERROR":
            raise RuntimeError(f"❌ [IG] 處理失敗：{res}")
    raise RuntimeError("❌ [IG] 處理超過 40 秒未完成")


def post_to_ig(caption: str, image_urls: list[str]):
    if not (IG_USER_ID and META_ACCESS_TOKEN):
        print("ℹ️ 尚未設定 IG_USER_ID 或 META_ACCESS_TOKEN，本次略過 IG 發布。", flush=True)
        return

    create_url = f"https://graph.facebook.com/v21.0/{IG_USER_ID}/media"
    imgs = image_urls[:10]

    if len(imgs) >= 2:
        print(f"⏳ [IG @miita.tw] 正在建立 {len(imgs)} 張輪播子容器...", flush=True)
        children_ids = []
        for idx, url in enumerate(imgs, 1):
            item_res = requests.post(
                create_url,
                data={
                    "image_url": url,
                    "is_carousel_item": "true",
                    "access_token": META_ACCESS_TOKEN
                },
                timeout=30
            ).json()
            item_id = item_res.get("id")
            if not item_id:
                raise RuntimeError(f"❌ [IG] 第 {idx} 張子圖建立失敗：{item_res}")
            wait_ig_container(item_id, max_wait=40)
            children_ids.append(item_id)

        print("⏳ [IG @miita.tw] 正在打包輪播主貼文...", flush=True)
        create_res = requests.post(
            create_url,
            data={
                "media_type": "CAROUSEL",
                "children": ",".join(children_ids),
                "caption": caption,
                "access_token": META_ACCESS_TOKEN
            },
            timeout=30
        ).json()
    else:
        print(f"⏳ [IG @miita.tw] 正在建立單圖容器：{imgs[0]}", flush=True)
        create_res = requests.post(
            create_url,
            data={
                "image_url": imgs[0],
                "caption": caption,
                "access_token": META_ACCESS_TOKEN
            },
            timeout=30
        ).json()

    creation_id = create_res.get("id")
    if not creation_id:
        raise RuntimeError(f"❌ [IG] 建立貼文失敗：{create_res}")

    wait_ig_container(creation_id, max_wait=40)

    pub_url = f"https://graph.facebook.com/v21.0/{IG_USER_ID}/media_publish"
    pub_res = requests.post(
        pub_url,
        data={"creation_id": creation_id, "access_token": META_ACCESS_TOKEN},
        timeout=30
    ).json()
    if "id" not in pub_res:
        raise RuntimeError(f"❌ [IG] 發布失敗：{pub_res}")
    print(f"✅ [IG @miita.tw] 自動發文成功：{pub_res}", flush=True)


# ================= 9. 雙平台主流程（互不干擾防呆） =================
if __name__ == "__main__":
    product = get_today_product()
    image_urls = fetch_product_images_from_web(
        product["base_url"],
        product.get("fallback_images", [])
    )

    copy_text = generate_promo_copy(product)
    print(f"📝 本次生成文案：\n{copy_text}", flush=True)

    errors = []

    # 1. 發布到 Threads（保留完整可點擊商品網址）
    try:
        post_to_threads(copy_text, image_urls)
    except Exception as e:
        print(e, flush=True)
        errors.append(str(e))

    # 2. 同步發布到 IG（@miita.tw，把無法點擊的長網址替換為引導點擊主頁連結）
    try:
        ig_caption = copy_text.replace(product["url"], "點擊 @miita.tw 主頁連結立即逛逛 👆")
        post_to_ig(ig_caption, image_urls)
    except Exception as e:
        print(e, flush=True)
        errors.append(str(e))

    if errors:
        raise RuntimeError(" | ".join(errors))
