import os
import json
import time
from datetime import datetime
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

# ================= 2. 商品資料庫 =================
PRODUCT_CATALOG = {
    "protective_sale": {
        "name": "MiiTA 醫創達 透氣拋棄式隔離衣／防護衣",
        "url": "https://miitamed.com/shop/protective-sale/?utm_source=social_auto&utm_medium=ai_post&utm_campaign=protective_sale",
        "images": [
            "https://miitamed.com/wp-content/uploads/9a4d7199-3c84-4cb5-b2b0-37ee7bbb629c.png",
        ],
        "target_audience": "醫院陪病家屬、長照探視者、長途搭機旅客、診所與照護機構採購",
        "search_tags": ["#陪病日常", "#居家照護", "#長照資源", "#防護衣", "#出國必備"],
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
        "role_prompt": "你是一位台灣醫療照護與機能服飾品牌行銷企劃，請為「MiiTA 醫創達 透氣拋棄式隔離衣／防護衣」寫一篇能打動陪病家屬與採購人員的社群貼文。",
        "opening_rule": "1. 開頭第一句直接戳中「陪病、搭機怕感染」或「傳統防護衣悶熱不透氣」的痛點，吸引人停下來看。",
        "middle_rule": "2. 中間自然帶出 MiiTA 隔離衣「透氣不悶汗、防潑水阻隔、單件獨立包裝好攜帶」的優勢，用詞務實合規，絕不誇大醫療療效（勿寫 100% 殺菌或完全防病毒）。",
        "fallback_copies": [
            "進出醫院陪病或搭機出國，穿防護衣最怕悶熱像洗三溫暖嗎？「MiiTA 醫創達 透氣拋棄式隔離衣」採用輕量高透氣防潑水不織布，阻隔飛沫與粉塵同時保持乾爽不悶汗。彈性袖口好穿脫，單件獨立包裝放包包超方便，個人備用或單位批量採購都適合 #陪病日常 #居家照護",
            "醫院探病、長照照護或工作防護，你需要多一層安心屏障。「MiiTA 透氣隔離衣／防護衣」兼顧防護力與透氣舒適度，不悶熱、不卡手，用完即丟衛生無負擔，讓陪病與照護過程更安心 #長照資源 #陪病日常",
        ],
    },
    "heartwear": {
        "name": "MiiTA 醫創達 遠紅外線熱感衣",
        "url": "https://miitamed.com/shop/heartwear/?utm_source=social_auto&utm_medium=ai_post&utm_campaign=heartwear",
        "images": [
            "https://miitamed.com/wp-content/uploads/%E8%88%92%E6%A3%89%E8%A1%A3%E6%AD%A3%E9%9D%A22-scaled.jpg",
            "https://miitamed.com/wp-content/uploads/%E8%88%92%E6%A3%89%E8%A1%A3%E8%83%8C%E9%9D%A2.png",
            "https://miitamed.com/wp-content/uploads/%E6%88%AA%E5%9C%96-2026-01-28-%E4%B8%8B%E5%8D%884.00.17.png",
            "https://miitamed.com/wp-content/uploads/%E7%99%BC%E7%86%B1%E8%A1%A3.png",
        ],
        "target_audience": "手腳冰冷族、怕冷長輩、淺眠者、機車通勤族",
        "search_tags": ["#手腳冰冷", "#保暖穿搭", "#發熱衣推薦", "#台灣製造", "#銀髮保暖"],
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
        "role_prompt": "你是一位台灣機能服飾品牌行銷企劃，請為「MiiTA 醫創達 遠紅外線熱感衣」寫一篇能打動怕冷族群與長輩家屬的社群輪播貼文。",
        "opening_rule": "1. 開頭第一句直接戳中怕冷或手腳冰冷睡不好的痛點（吸引人停下來看）。",
        "middle_rule": "2. 中間自然帶出這件「遠紅外線熱感衣」為什麼跟一般發熱衣不同（白天打底、晚上可直接當睡衣，台灣製造親膚不悶汗）。",
        "fallback_copies": [
            "晚上蓋厚被子還是手腳冰冷到睡不著嗎？試試把「MiiTA 遠紅外線熱感衣」直接當暖睡衣穿！台灣製造遠紅外線機能布料，溫和蓄熱、透氣不悶汗，白天當百搭發熱打底、晚上直接穿著睡，一件抵兩件超實穿 #手腳冰冷 #發熱衣推薦",
            "台灣早晚溫差大，穿太厚進室內又悶熱？這件「MiiTA 遠紅外線熱感衣」輕薄親膚不臃腫，靠遠紅外線溫和蓄熱保暖，白天當打底衣俐落有型，回家直接當居家睡眠衣超放鬆，男女同款台灣製造 #保暖穿搭 #台灣製造",
        ],
    },
    "emf_vest": {
        "name": "MiiTA 日本研發設計 電磁波防護背心",
        "url": "https://core.newebpay.com/EPG/miita/Epioi4",
        "images": [
            "https://miitamed.com/wp-content/uploads/2020/02/千鳥紋大圖.jpg",
            "https://miitamed.com/wp-content/uploads/Gemini_Generated_Image_38y5ti38y5ti38y5.jpeg",
            "https://miitamed.com/wp-content/uploads/Gemini_Generated_Image_fht2uffht2uffht2-1.jpeg",
            "https://miitamed.com/wp-content/uploads/Gemini_Generated_Image_fht2uffht2uffht2.jpeg",
            "https://miitamed.com/wp-content/uploads/Gemini_Generated_Image_51d7i751d7i751d7.jpeg",
        ],
        "target_audience": "孕期與備孕媽咪、長時間使用電腦的上班族、廚房家電料理族群",
        "search_tags": ["#孕期日常", "#生活保健", "#居家好物", "#上班族日常", "#日系穿搭"],
        "selling_points": [
            "布料通過工研院檢測，具 43dB（約 99%）屏蔽效能，針對胸腹核心覆蓋區域降低正面電磁波暴露量",
            "日系無袖背心剪裁＋黑色滾邊、背後雙釦與前片雙口袋，居家下廚或辦公穿搭自然不突兀",
            "無色無味無化學添加、可中性洗劑柔洗；現貨：經典灰黑千鳥格紋(M)、活力紅藍格紋(L)、典雅深藍綠格紋(M)（知性灰白直條紋缺貨）",
        ],
        "angles": [
            "懷孕期間或每天長時間對著電腦、Wi-Fi 與手機，把經過工研院檢測的防護背心穿在胸腹核心，多一層穩定的日常物理阻隔",
            "下廚常使用電磁爐、微波爐等廚房家電，日系無袖罩衫版型隨手套上不悶熱，前片雙口袋放計時器或手機也很順手",
            "電磁波在空間中具有折射與繞射特性，穿戴式防護衣雖無法做到完全零死角，但搭配保持適當家電距離，能有效降低正面暴露量",
        ],
        "role_prompt": "你是一位客觀、誠實、不誇大的台灣健康與機能服飾品牌企劃，請為「MiiTA 日本研發設計 電磁波防護背心」寫一篇知識型兼具日常推薦的社群貼文。",
        "opening_rule": "1. 開頭第一句從孕期、長時間打電腦或下廚使用廚房家電的日常場景切入，語氣誠實溫暖。",
        "middle_rule": "2. 中間自然帶出布料通過工研院檢測 43dB（約 99%）、無化學添加與現貨花色尺寸（灰黑千鳥格紋 M、紅藍格紋 L、深藍綠格紋 M），並客觀說明物理防護原理與搭配距離使用，絕不宣稱 100% 完全隔絕或誇大療效。",
        "fallback_copies": [
            "懷孕後或每天長時間對著電腦、手機與廚房家電，總想幫身體多加一層安心防護嗎？「MiiTA 日本研發設計 電磁波防護背心」布料通過工研院檢測（43dB / 約 99% 屏蔽效能），無色無味無化學添加，日系背心剪裁日常穿也不突兀。現貨提供灰黑千鳥格紋(M)、紅藍格紋(L)、深藍綠格紋(M) #孕期日常 #生活保健",
            "電磁波在空間中會折射與繞射，防護衣雖無法做到完全零死角，但把通過檢測的屏蔽布料穿在胸腹核心，再搭配保持適當家電距離，就能有效降低正面暴露量。「MiiTA 電磁波防護背心」背後雙釦＋前片雙口袋設計，辦公、下廚都順手，現貨三色供應中 #居家好物 #上班族日常",
        ],
    },
    "miita_leg_bag": {
        "name": "MiiTA 醫創達 隱藏式腿帶",
        "url": "https://miitamed.com/shop/miita-leg-bag/?utm_source=social_auto&utm_medium=ai_post&utm_campaign=miita_leg_bag",
        "images": [
            "https://miitamed.com/wp-content/uploads/%E8%85%BF%E5%B8%B6-1.jpeg",
            "https://miitamed.com/wp-content/uploads/b38cd8ef8300450b8c21fef1bae4e57f.jpeg",
            "https://miitamed.com/wp-content/uploads/2967f73b2358095b3bec1bd8456661c0.jpeg",
            "https://miitamed.com/wp-content/uploads/42ffd2a40d17ecd02658181d27468fb7.jpeg",
        ],
        "target_audience": "導尿管使用者、術後復健患者、銀髮長輩與居家照顧家屬",
        "search_tags": ["#居家照護", "#術後照護", "#長照資源", "#銀髮生活", "#無障礙設計"],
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
        "role_prompt": "你是一位溫暖專業的台灣銀髮與術後照護品牌企劃，請為「MiiTA 醫創達 隱藏式腿帶」寫一篇貼心、尊重使用者尊嚴的社群貼文。",
        "opening_rule": "1. 開頭用同理心點出導尿管照護者在「外出散步、就醫」時怕被看見、怕管線拉扯或滑落的不便。",
        "middle_rule": "2. 中間自然介紹「MiiTA 隱藏式腿帶」如何穩固貼合、親膚透氣且能完美隱藏於褲管內，兼顧安全與生活尊嚴。",
        "fallback_copies": [
            "導尿管照護期間想出門散步或回診，總要提著袋子遮遮掩掩、又怕走路滑落拉扯嗎？「MiiTA 隱藏式腿帶」採用親膚高彈力透氣布料，穩固服貼不勒腿，輕鬆隱藏在長褲內，讓長輩與術後朋友外出活動更有尊嚴與安全感 #居家照護 #術後照護",
            "細節貼心一點，照護就輕鬆很多。「MiiTA 醫創達 隱藏式腿帶」專為舒適固定設計，透氣不悶汗、穿脫調整好上手，有效減少晃動拉扯感，日常居家與外出就醫都安心 #長照資源 #銀髮生活",
        ],
    },
    "unipant": {
        "name": "MiiTA 醫創達 隱藏式尿袋褲",
        "url": "https://miitamed.com/shop/unipant/?utm_source=social_auto&utm_medium=ai_post&utm_campaign=unipant",
        "images": [
            "https://miitamed.com/wp-content/uploads/%E8%85%BF%E5%B8%B6-%E9%9A%B1%E8%97%8F%E5%BC%8F%E5%B0%BF%E8%A2%8B%E8%A4%B2%E4%B8%BB%E9%A0%81-scaled.jpeg",
        ],
        "target_audience": "掛尿袋出門的長輩與術後病友、居家照顧家屬、復健科與護理之家",
        "search_tags": ["#居家照護", "#術後照護", "#長照輔具", "#銀髮穿搭", "#照顧者日常"],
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
        "role_prompt": "你是一位溫暖專業的台灣照護服飾品牌企劃，請為「MiiTA 醫創達 隱藏式尿袋褲」寫一篇有溫度、尊重長輩與病友尊嚴的社群貼文。",
        "opening_rule": "1. 開頭點出許多術後病友或長輩因為掛著尿袋，覺得尷尬而足不出戶的心境。",
        "middle_rule": "2. 中間自然介紹「MiiTA 隱藏式尿袋褲」外觀像一般休閒長褲、內建專屬收納與排空動線，讓使用者體面出門、照顧者也更省力。",
        "fallback_copies": [
            "許多術後朋友或長輩因為掛著引流袋，總覺得尷尬而不敢出門散步嗎？「MiiTA 隱藏式尿袋褲」外觀就像一般舒適休閒褲，內建專屬隱藏收納空間與順手開口，不拉扯、不外露，讓家人體面安心走出戶外 #居家照護 #術後照護",
            "照顧家人，從一件貼心的褲子開始。「MiiTA 醫創達 隱藏式尿袋褲」兼顧穿著舒適與照護便利，管線妥善固定不晃動，排空觀察也順手，無論醫院回診或日常居家休養都更自在有尊嚴 #長照輔具 #照顧者日常",
        ],
    },
    "scs_304_2": {
        "name": "咖啡職人晃行產品 TCS-22 純鈦杯測匙",
        "url": "https://miitamed.com/shop/scs-304-2/?utm_source=social_auto&utm_medium=ai_post&utm_campaign=scs_304_2",
        "images": [
            "https://miitamed.com/wp-content/uploads/product_l_1447756-1.jpg",
        ],
        "target_audience": "精品咖啡師、自家烘豆師、手沖咖啡玩家、咖啡器材控",
        "search_tags": ["#手沖咖啡", "#精品咖啡", "#咖啡器具", "#咖啡日常", "#杯測"],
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
        "role_prompt": "你是一位懂精品咖啡器材的質感生活企劃，請為「咖啡職人晃行產品 TCS-22 純鈦杯測匙」寫一篇有品味、能打動咖啡師與手沖愛好者的社群貼文。",
        "opening_rule": "1. 開頭從「品飲精品咖啡最怕金屬味干擾風味」或「週日享受純粹手沖／杯測時光」切入。",
        "middle_rule": "2. 中間自然帶出「TCS-22 純鈦杯測匙」純鈦無異味、輕量順手、耐酸鹼好保養的職人級細節。",
        "fallback_copies": [
            "品飲精品咖啡時，你是否也曾在意一般金屬湯匙帶來的微妙鐵味？「咖啡職人晃行 TCS-22 純鈦杯測匙」以純鈦材質打造，無金屬異味、耐酸鹼不殘留氣味，完美呈現每一支豆子最真實的風味層次，手感輕盈順手，咖啡迷必收 #手沖咖啡 #精品咖啡",
            "週日咖啡時光，用更純粹的器具對待好豆子 ☕「TCS-22 純鈦杯測匙」兼具極致輕量化手感與精準啜吸弧度，純鈦材質穩定無異味、清洗保養超輕鬆，無論專業杯測或居家手沖試味都超順手 #咖啡器具 #咖啡日常",
        ],
    },
}

# ================= 3. 一週七天排程對照表 =================
WEEKDAY_SCHEDULE = {
    0: "protective_sale",  # 星期一：隔離衣／防護衣
    1: "heartwear",        # 星期二：遠紅外線熱感衣
    2: "emf_vest",         # 星期三：電磁波防護背心
    3: "heartwear",        # 星期四：遠紅外線熱感衣
    4: "unipant",          # 星期五：隱藏式尿袋褲
    5: "miita_leg_bag",    # 星期六：隱藏式腿帶
    6: "scs_304_2",        # 星期日：咖啡職人晃行產品 TCS-22 純鈦杯測匙
}

STABLE_MODELS = ["gemini-2.5-flash", "gemini-2.5-flash-lite"]


def check_tokens_health():
    """檢查 Threads Token 是否即將到期（60天效期），於日誌發出提醒"""
    try:
        res = requests.get(
            "https://graph.threads.net/v1.0/me",
            params={"fields": "id,username", "access_token": THREADS_ACCESS_TOKEN},
            timeout=15
        ).json()
        if "error" in res:
            print(f"🚨 [警告] Threads Token 可能已過期或異常：{res['error'].get('message')}", flush=True)
    except Exception:
        pass


def get_today_product() -> dict:
    now_tw = datetime.now(ZoneInfo("Asia/Taipei"))
    force_day = os.environ.get("FORCE_WEEKDAY", "").strip()
    weekday = int(force_day) if force_day != "" else now_tw.weekday()

    product_key = WEEKDAY_SCHEDULE[weekday]
    product = PRODUCT_CATALOG[product_key]
    day_label = WEEKDAY_NAMES[weekday]
    print(f"🗓️ 台灣時間：{now_tw:%Y-%m-%d %H:%M}（{day_label}）→ 今日主打商品：{product['name']}", flush=True)
    return product


# ================= 4. 生成「主貼文（無連結高觸及）」＋「第一則留言（直購連結）」 =================
def generate_promo_copy(product: dict) -> tuple[str, str]:
    now_tw = datetime.now(ZoneInfo("Asia/Taipei"))
    _, iso_week, iso_weekday = now_tw.isocalendar()
    angles = product["angles"]
    angle = angles[(iso_week + iso_weekday) % len(angles)]
    points_text = "\n".join(f"- {p}" for p in product["selling_points"])
    tags_text = "、".join(product["search_tags"])

    prompt = f"""
{product["role_prompt"]}

【目標受眾】：{product["target_audience"]}
【本次主打切角】：{angle}
【產品核心賣點】：
{points_text}

【撰寫規則（請嚴格遵守）】：
{product["opening_rule"]}
{product["middle_rule"]}
3. 「絕對不要」在主貼文中放任何網址或 http 連結（連結會放在第一則留言，避免社群演算法降觸及）。
4. 結尾用一句自然問句引導目標受眾留言互動，並從【{tags_text}】中挑選 2 個最精準的標籤放在文末。
5. 字數控制在 130~190 個繁體中文字，台灣自然口語、溫暖真誠。不要輸出任何前言或標題，直接給主貼文內容。
"""
    reply_text = f"想看「{product['name']}」的完整尺寸、規格與現貨優惠，可以直接點這裡了解（機構／團購批量需求也歡迎官網洽詢）👇\n{product['url']}"

    for model in STABLE_MODELS:
        print(f"⏳ 正在呼叫 Gemini ({model})...", flush=True)
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={GEMINI_API_KEY}"
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.85}
        }
        try:
            resp = requests.post(url, json=payload, timeout=90).json()
        except Exception as e:
            print(f"⚠️ {model} 連線異常：{e}", flush=True)
            continue

        if "candidates" in resp:
            main_text = resp["candidates"][0]["content"]["parts"][0]["text"].strip()
            if main_text:
                print(f"✅ 文案生成成功（{model}）", flush=True)
                return main_text, reply_text
        print(f"⚠️ {model} 略過：{resp.get('error', {}).get('message', resp)}", flush=True)

    print("ℹ️ Gemini 暫時忙碌，啟用無連結高觸及備用文案。", flush=True)
    fallback = product["fallback_copies"][(iso_week + iso_weekday) % len(product["fallback_copies"])]
    return fallback, reply_text


# ================= 5. 自動發布到 Threads（主貼文無連結 ＋ 第一則留言放直購網址） =================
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


def post_to_threads(main_text: str, reply_text: str, image_urls: list[str]):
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
                "text": main_text,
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
                "text": main_text,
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
    main_post_id = pub_res.get("id")
    if not main_post_id:
        raise RuntimeError(f"❌ [Threads] 發布失敗：{pub_res}")
    print(f"✅ [Threads] 主貼文發布成功：{main_post_id}", flush=True)

    # 接著把直購連結發在第一則留言，既不傷演算法觸及，又能讓有興趣的買家直接點擊購買
    time.sleep(5)
    c2 = requests.post(
        create_url,
        data={
            "media_type": "TEXT",
            "text": reply_text,
            "reply_to_id": main_post_id,
            "access_token": THREADS_ACCESS_TOKEN
        },
        timeout=20
    ).json()
    reply_cid = c2.get("id")
    if reply_cid:
        time.sleep(3)
        p2 = requests.post(
            pub_url,
            data={"creation_id": reply_cid, "access_token": THREADS_ACCESS_TOKEN},
            timeout=20
        ).json()
        print(f"✅ [Threads] 第一則購買連結留言發布成功：{p2.get('id')}", flush=True)


# ================= 6. 同步發布多圖輪播到 IG（@miita.tw） =================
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
                    "media_type": "IMAGE",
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


# ================= 7. 雙平台主流程 =================
if __name__ == "__main__":
    check_tokens_health()
    product = get_today_product()
    image_urls = [u.strip() for u in product.get("images", []) if u and u.strip()]

    if not image_urls:
        print(f"⚠️ 商品「{product['name']}」尚未設定圖片網址，本次略過發文，不中斷排程。", flush=True)
        raise SystemExit(0)

    main_text, reply_text = generate_promo_copy(product)
    print(f"📝 本次生成主貼文：\n{main_text}\n------------------", flush=True)

    errors = []

    # 1. 發布到 Threads（主貼文無連結高觸及 ＋ 第一則留言放直購網址）
    try:
        post_to_threads(main_text, reply_text, image_urls)
    except Exception as e:
        print(e, flush=True)
        errors.append(str(e))

    # 2. 同步發布到 IG（@miita.tw，引導點擊主頁連結或留言洽詢）
    try:
        ig_caption = f"{main_text}\n\n—\n想了解完整尺寸與現貨優惠，請點擊 @miita.tw 主頁簡介連結逛逛（機構／團購批量採購也歡迎私訊洽詢）👆"
        post_to_ig(ig_caption, image_urls)
    except Exception as e:
        print(e, flush=True)
        errors.append(str(e))

    if errors:
        raise RuntimeError(" | ".join(errors))
