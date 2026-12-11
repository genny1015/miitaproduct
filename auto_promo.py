import os
import time
import xml.etree.ElementTree as ET
from datetime import datetime
from urllib.parse import quote
from zoneinfo import ZoneInfo
import requests

# ================= 1. 環境變數 =================
GEMINI_API_KEY = os.environ["GEMINI_API_KEY"].strip()
THREADS_USER_ID = os.environ["THREADS_USER_ID"].strip()
THREADS_ACCESS_TOKEN = os.environ["THREADS_ACCESS_TOKEN"].strip()

# IG 雙平台同步設定（設定 IG_USER_ID 與 META_ACCESS_TOKEN 後自動同步發布）
IG_USER_ID = os.environ.get("IG_USER_ID", "").strip()
META_ACCESS_TOKEN = os.environ.get("META_ACCESS_TOKEN", "").strip()

WEEKDAY_NAMES = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"]
APP_SERIES_URL = "https://miitamed.com/%e6%99%ba%e6%85%a7%e5%81%a5%e5%ba%b7-app-%e7%b3%bb%e5%88%97/"

# ================= 2. 商品與服務資料庫 =================
PRODUCT_CATALOG = {
    "ios_app_dev": {
        "name": "MiiTA 智慧健康 App 系列與原生 iOS 開發",
        "url": APP_SERIES_URL,
        # 聚焦健康醫學、飲食減脂與健康管理 App 畫面（若有新的健康醫學圖可放第一行當首圖）
        "images": [
            "https://miitamed.com/wp-content/uploads/%E6%88%AA%E5%9C%96-2026-11-21-%E4%B8%8B%E5%8D%882.19.01.png",
            "https://miitamed.com/wp-content/uploads/1024x1024bb.png",
            "https://miitamed.com/wp-content/uploads/kidney-icon1.jpeg",
        ],
        "target_audience": "想輕鬆管理飲食體重的人、診所與衛教團隊、關注日常保健與飲水紀錄的族群",
        "search_tags": ["#智慧健康", "#減脂日記", "#健康管理", "#App推薦"],
        "selling_points": [
            "「黑熊減脂」、「熊愛你」iOS App 正式上架 App Store，零廣告、10 秒輕鬆記錄三餐與體重",
            "結合健康管理與醫學衛教思維打造，介面直覺好讀、不複雜",
            "同時開放診所衛教、研究計畫與健康品牌洽詢輕量 iOS App 客製開發",
        ],
        "angles": [
            "減脂跟健康管理總是三天就放棄？把「黑熊減脂」放進 iPhone，每天 10 秒記下三餐與體重曲線，點進去就能直接下載",
            "健康紀錄不該像寫醫學報告一樣壓力山大！「黑熊減脂」與「熊愛你」用可愛直覺的介面陪你養成好代謝",
            "診所衛教或健康品牌想做一款病友與學員真正願意每天打開的 iOS App，點進來看看我們的智慧健康系列與客製方案",
        ],
        "role_prompt": "你是一位兼具健康管理專業與親切口吻的台灣數位健康企劃，請為「MiiTA 智慧健康 App 系列」寫一篇簡短、生活化、引導大家點進連結下載體驗的貼文。",
        "opening_rule": "1. 標題後用 1～2 句健康生活日常痛點開場（例如：飲食減脂、喝水或健康紀錄太繁瑣讓人半途而廢）。",
        "middle_rule": "2. 簡單帶出 MiiTA「黑熊減脂」、「熊愛你」等 iOS 健康應用零廣告、好上手，最後明確引導大家「點留言區連結就能直接前往下載體驗」。",
        "fallback_copies": [
            "【減脂跟健康紀錄總是三天就放棄？換個可愛無壓力的方式吧 🐻】\n\n介面太複雜真的讓人懶得打開！「黑熊減脂」跟「熊愛你」主打零廣告、10 秒輕鬆記三餐與體重趨勢，陪你無痛養成好習慣。點留言區連結進去就能直接下載體驗 👇 #智慧健康 #減脂日記",
            "【把健康管理變簡單，每天 10 秒看見身體的小進步 📱】\n\n結合健康管理思維打造的「黑熊減脂」與「熊愛你」iOS App 已經正式上架，清爽好讀零負擔；診所衛教或健康品牌也歡迎洽詢專屬 App 開發。點留言區連結直接下載試用看看 👇 #健康管理 #App推薦",
        ],
    },
    "protective_sale": {
        "name": "MiiTA 醫創達 透氣拋棄式隔離衣／防護衣",
        "url": "https://miitamed.com/shop/protective-sale/?utm_source=social_auto&utm_medium=ai_post&utm_campaign=protective_sale",
        "images": [
            "https://miitamed.com/wp-content/uploads/9a4d7199-3c84-4cb5-b2b0-37ee7bbb629c.png",
        ],
        "target_audience": "醫院陪病家屬、長照探視者、長途搭機旅客、診所採購",
        "search_tags": ["#陪病日常", "#出國必備", "#居家照護"],
        "selling_points": [
            "輕量高透氣防潑水不織布，久穿不悶汗",
            "單件獨立包裝好攜帶，個人備用或單位採購皆宜",
        ],
        "angles": [
            "進出醫院陪病或搭機出國，多備一件輕量透氣隔離衣，隔絕飛沫又不悶熱",
            "單件獨立包裝放隨身包不佔位，用完即丟衛生又安心",
        ],
        "role_prompt": "你是一位貼心的台灣生活照護企劃，請為「MiiTA 透氣拋棄式隔離衣」寫一篇簡短好讀、引導大家了解的貼文。",
        "opening_rule": "1. 標題後用一句話點出「跑醫院陪病」或「搭長途飛機」怕悶熱又想多一層防護的心情。",
        "middle_rule": "2. 簡單帶出輕量透氣、防潑水、單件獨立包裝（不誇大療效），引導點留言連結看規格。",
        "fallback_copies": [
            "【跑醫院陪病或搭長途飛機，隨身包多塞這一樣超安心】\n\n怕人擠人又怕傳統防護衣悶到爆汗？「MiiTA 透氣拋棄式隔離衣」輕量防潑水不悶熱，單件獨立包裝放包包完全不佔位。想看詳細規格或備貨優惠，點留言區連結逛逛 👇 #陪病日常 #出國必備",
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
        "target_audience": "手腳冰冷族、怕冷長輩、淺眠者",
        "search_tags": ["#手腳冰冷", "#保暖穿搭", "#台灣製造"],
        "selling_points": [
            "遠紅外線熱感布料，溫和蓄熱不悶汗",
            "台灣製造、男女同款，白天打底＋晚上當睡衣兩用",
        ],
        "angles": [
            "躲進被窩腳底還是冰涼？直接把遠紅外線熱感衣當暖睡衣穿，溫和蓄熱一夜好眠",
            "早晚溫差大不想穿成米其林，輕薄親膚一件抵兩件",
        ],
        "role_prompt": "你是一位懂台灣怕冷族心聲的穿搭企劃，請為「MiiTA 遠紅外線熱感衣」寫一篇簡短好讀、引導點擊的貼文。",
        "opening_rule": "1. 標題後用一句話戳中「被窩裡腳底像冰棒」或「早晚溫差大」的日常共鳴。",
        "middle_rule": "2. 簡單帶出台灣製造、白天打底＋晚上直接當睡衣的優點，引導點留言連結看尺寸。",
        "fallback_copies": [
            "【躲進被窩腳底還是像冰棒？試試把這件直接當暖睡衣】\n\n台灣製造「MiiTA 遠紅外線熱感衣」，溫和蓄熱又不悶汗，白天當俐落打底、晚上直接穿著睡，一件抵兩件超實穿。想看男女尺寸與優惠，點留言區連結了解 👇 #手腳冰冷 #保暖穿搭",
        ],
    },
    "emf_vest": {
        "name": "MiiTA 日本研發設計 電磁波防護背心",
        "url": "https://core.newebpay.com/EPG/miita/Epioi4",
        "images": [
            "https://miitamed.com/wp-content/uploads/2020/02/%E5%8D%83%E9%B3%A5%E7%B4%8B%E5%A4%A7%E5%9C%96.jpg",
            "https://miitamed.com/wp-content/uploads/Gemini_Generated_Image_38y5ti38y5ti38y5.jpeg",
            "https://miitamed.com/wp-content/uploads/Gemini_Generated_Image_fht2uffht2uffht2-1.jpeg",
            "https://miitamed.com/wp-content/uploads/Gemini_Generated_Image_fht2uffht2uffht2.jpeg",
            "https://miitamed.com/wp-content/uploads/Gemini_Generated_Image_51d7i751d7i751d7.jpeg",
        ],
        "target_audience": "孕期與備孕媽咪、長時間用電腦上班族、廚房料理族群",
        "search_tags": ["#孕期日常", "#生活保健", "#居家好物"],
        "selling_points": [
            "布料通過工研院檢測 43dB（約 99%）屏蔽效能，無化學添加",
            "日系背心剪裁＋前片雙口袋，現貨：灰黑千鳥格紋(M)、紅藍格紋(L)、深藍綠格紋(M)",
        ],
        "angles": [
            "孕期或每天長時間對著電腦與廚房家電，幫胸腹核心多加一層日常物理緩衝",
        ],
        "role_prompt": "你是一位誠實接地氣的品牌企劃，請為「MiiTA 電磁波防護背心」寫一篇簡短、不誇大、引導了解的貼文。",
        "opening_rule": "1. 標題後用一句話聊每天盯電腦、滑手機或下廚用家電的日常。",
        "middle_rule": "2. 簡單帶出工研院檢測布料、日系剪裁與現貨花色（不宣稱 100% 隔絕），引導點留言連結看細節。",
        "fallback_copies": [
            "【每天對著電腦跟廚房家電好幾小時，幫身體多留一層緩衝】\n\n「MiiTA 電磁波防護背心」採用工研院檢測屏蔽布料，無化學添加，日系背心剪裁居家或辦公穿都自然。現貨三色供應中，想看花色與尺寸請點留言區連結 👇 #孕期日常 #生活保健",
        ],
    },
    "unipant": {
        "name": "MiiTA 醫創達 隱藏式尿袋褲",
        "url": "https://miitamed.com/shop/unipant/?utm_source=social_auto&utm_medium=ai_post&utm_campaign=unipant",
        "images": [
            "https://miitamed.com/wp-content/uploads/%E8%85%BF%E5%B8%B6-%E9%9A%B1%E8%97%8F%E5%BC%8F%E5%B0%BF%E8%A2%8B%E8%A4%B2%E4%B8%BB%E9%A0%81-scaled.jpeg",
        ],
        "target_audience": "掛尿袋出門的長輩與術後病友、居家照顧家屬",
        "search_tags": ["#居家照護", "#術後照護", "#長照輔具"],
        "selling_points": [
            "外觀像一般休閒長褲，內建專屬隱藏收納與排空動線",
            "不拉扯不外露，讓長輩體面散步、回診更自在",
        ],
        "angles": [
            "不用再拿外套遮遮掩掩，一件外觀如休閒褲的隱藏式尿袋褲，讓長輩安心出門走走",
        ],
        "role_prompt": "你是一位溫暖尊重長輩尊嚴的照護品牌企劃，請為「MiiTA 隱藏式尿袋褲」寫一篇簡短溫暖、引導了解的貼文。",
        "opening_rule": "1. 標題後用一句溫柔的話點出術後或帶著引流袋出門想維持體面自在的心情。",
        "middle_rule": "2. 簡單帶出隱藏式內袋與休閒褲外觀，引導點留言連結看版型介紹。",
        "fallback_copies": [
            "【不用再拿外套遮遮掩掩，一件褲子讓長輩體面出門散步】\n\n「MiiTA 隱藏式尿袋褲」外觀就像一般休閒長褲，內建專屬收納與順手排空設計，不拉扯也不尷尬，回診或散步都更自在。想看詳細版型介紹，歡迎點留言區連結 👇 #居家照護 #術後照護",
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
        "target_audience": "導尿管使用者、術後復健患者與照顧家屬",
        "search_tags": ["#居家照護", "#銀髮生活", "#無障礙設計"],
        "selling_points": [
            "親膚高彈力透氣布料，穩固服貼不勒腿、不易滑落",
            "輕鬆隱藏於褲管內，外出活動更安心",
        ],
        "angles": [
            "走路怕滑落、太緊又勒腿？用親膚透氣隱藏式腿帶穩固貼合，出門活動少一點拉扯感",
        ],
        "role_prompt": "你是一位貼心務實的照護品牌企劃，請為「MiiTA 隱藏式腿帶」寫一篇簡短、引導了解的貼文。",
        "opening_rule": "1. 標題後用一句話點出一般固定帶容易滑落或勒腿的不便。",
        "middle_rule": "2. 簡單帶出親膚透氣、藏於褲管不外露的特點，引導點留言連結看看。",
        "fallback_copies": [
            "【最怕「不夠緊會滑落、太緊又勒腿」？照護固定其實可以更溫柔】\n\n「MiiTA 隱藏式腿帶」採用親膚透氣高彈力材質，穩固貼合腿部、低調藏在褲管裡，走動或回診都更踏實。想了解穿戴方式與尺寸，請點留言區連結 👇 #居家照護 #銀髮生活",
        ],
    },
    "scs_304_2": {
        "name": "咖啡職人晃行產品 TCS-22 純鈦杯測匙",
        "url": "https://miitamed.com/shop/scs-304-2/?utm_source=social_auto&utm_medium=ai_post&utm_campaign=scs_304_2",
        "images": [
            "https://miitamed.com/wp-content/uploads/product_l_1447756-1.jpg",
        ],
        "target_audience": "手沖咖啡玩家、精品咖啡師、咖啡器材控",
        "search_tags": ["#手沖咖啡", "#精品咖啡", "#咖啡日常"],
        "selling_points": [
            "純鈦材質無金屬異味，完整還原精品咖啡原始風味",
            "輕量順手、耐酸鹼好清洗",
        ],
        "angles": [
            "喝精品咖啡最怕湯匙帶出淡淡鐵味出戲，換成純鈦杯測匙，只留最純粹的咖啡香",
        ],
        "role_prompt": "你是一位熱愛咖啡的質感企劃，請為「TCS-22 純鈦杯測匙」寫一篇簡短、像同好聊天的貼文。",
        "opening_rule": "1. 標題後用一句話聊泡好咖啡時怕金屬湯匙影響風味的小細節。",
        "middle_rule": "2. 簡單帶出純鈦無異味、輕量好清洗，引導點留言連結逛逛。",
        "fallback_copies": [
            "【好不容易買到喜歡的精品豆，別讓湯匙的金屬味搶走風采 ☕】\n\n換成「TCS-22 純鈦杯測匙」之後，純鈦無異味、拿起來又輕又順手，不管杯測還是日常試味都超乾淨。想幫自己的咖啡器材升級，點留言區連結看看 👇 #手沖咖啡 #精品咖啡",
        ],
    },
}

# ================= 3. 每天排程都包含 App（每天 2 項輪替，App 天天在列） =================
WEEKDAY_SCHEDULE = {
    0: ["ios_app_dev", "protective_sale"],   # 星期一
    1: ["ios_app_dev", "heartwear"],         # 星期二
    2: ["ios_app_dev", "emf_vest"],          # 星期三
    3: ["ios_app_dev", "unipant"],           # 星期四
    4: ["ios_app_dev", "miita_leg_bag"],     # 星期五
    5: ["ios_app_dev", "heartwear"],         # 星期六
    6: ["ios_app_dev", "scs_304_2"],         # 星期日
}

STABLE_MODELS = ["gemini-2.5-flash", "gemini-2.5-flash-lite"]


def sanitize_image_url(url: str) -> str:
    """確保圖片網址中的非 ASCII 字元皆正確編碼"""
    return quote(url.strip(), safe=":/?=&%#")


def fetch_google_trends_tw(limit: int = 6) -> list[str]:
    """從 Google Trends 台灣 RSS 抓取當下熱搜關鍵字，失敗時安全退回"""
    rss_url = "https://trends.google.com/trending/rss?geo=TW"
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "application/rss+xml, application/xml, text/xml;q=0.9, */*;q=0.8",
    }
    try:
        resp = requests.get(rss_url, headers=headers, timeout=15)
        resp.raise_for_status()
        root = ET.fromstring(resp.content)
        keywords = []
        for item in root.findall(".//item/title"):
            if item.text:
                kw = item.text.strip()
                if kw and kw not in keywords:
                    keywords.append(kw)
            if len(keywords) >= limit:
                break
        if keywords:
            print(f"🔥 成功抓取台灣熱搜：{', '.join(keywords)}", flush=True)
        return keywords
    except Exception as e:
        print(f"⚠️ Google Trends 抓取略過：{e}", flush=True)
        return []


def check_tokens_health():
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

    force_item = os.environ.get("FORCE_ITEM", "").strip()
    if force_item and force_item in PRODUCT_CATALOG:
        product = PRODUCT_CATALOG[force_item]
        print(f"🎯 手動指定發文項目：{product['name']}", flush=True)
        return product

    force_day = os.environ.get("FORCE_WEEKDAY", "").strip()
    weekday = int(force_day) if force_day != "" else now_tw.weekday()

    candidates = WEEKDAY_SCHEDULE[weekday]
    _, iso_week, _ = now_tw.isocalendar()
    product_key = candidates[(iso_week + weekday) % len(candidates)]
    product = PRODUCT_CATALOG[product_key]
    day_label = WEEKDAY_NAMES[weekday]
    print(f"🗓️ 台灣時間：{now_tw:%Y-%m-%d %H:%M}（{day_label}，第 {iso_week} 週）→ 今日輪值：{product['name']}", flush=True)
    return product


# ================= 4. 生成「簡短吸睛標題 ＋ 輕量生活文 ＋ 強引導下載」 =================
def generate_promo_copy(product: dict) -> tuple[str, str]:
    now_tw = datetime.now(ZoneInfo("Asia/Taipei"))
    _, iso_week, iso_weekday = now_tw.isocalendar()
    day_label = WEEKDAY_NAMES[now_tw.weekday()]

    hot_trends = fetch_google_trends_tw(limit=6)
    trends_line = "、".join(hot_trends) if hot_trends else "AI 工具應用、年末新目標、健康自律"

    angles = product["angles"]
    angle = angles[(iso_week + iso_weekday) % len(angles)]
    points_text = "\n".join(f"- {p}" for p in product["selling_points"])
    tags_text = "、".join(product["search_tags"])

    prompt = f"""
{product["role_prompt"]}

【發文時間】：台灣時間 {now_tw:%Y/%m/%d}（{day_label}）
【今日台灣熱搜參考】：{trends_line}
【目標受眾】：{product["target_audience"]}
【主打切角】：{angle}
【核心賣點】：
{points_text}

【撰寫規則（請嚴格遵守，務必簡短有力）】：
0. **第一行必須是吸睛短標題**：用全形方括號包起來，例如【減脂紀錄總是三天就放棄？換個可愛方式吧 🐻】，空一行後寫正文。
{product["opening_rule"]}
{product["middle_rule"]}
3. **文字要簡單好讀、節奏明快**：不要寫長篇大論，用 2～3 句口語短句把亮點講清楚就好；若熱搜有相關的生活／健康／科技話題可自然帶入，無關則直接切入健康生活共鳴。
4. **強引導點擊與下載**：文末用一句親切的話引導大家點擊第一則留言連結去「直接下載體驗或了解詳情」（不要在主貼文放網址）。
5. 從【{tags_text}】挑 2 個標籤放最後。含標題總字數控制在 **85～130 個繁體中文字**，直接輸出貼文內容，不要前言。
"""
    if product["url"] == APP_SERIES_URL:
        reply_text = f"點這裡進去看 MiiTA 智慧健康 App 家族，直接前往 App Store 下載「黑熊減脂」、「熊愛你」（也歡迎洽詢客製 App）👇\n{APP_SERIES_URL}"
    else:
        reply_text = (
            f"👉 點這裡看「{product['name']}」完整介紹與優惠：\n{product['url']}\n\n"
            f"📱 想下載 MiiTA 智慧健康 App（黑熊減脂、熊愛你）點這裡：\n{APP_SERIES_URL}"
        )

    for model in STABLE_MODELS:
        print(f"⏳ 正在呼叫 Gemini ({model})...", flush=True)
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={GEMINI_API_KEY}"
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.9}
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

    print("ℹ️ Gemini 暫時忙碌，啟用簡潔備用文案。", flush=True)
    fallback = product["fallback_copies"][(iso_week + iso_weekday) % len(product["fallback_copies"])]
    return fallback, reply_text


# ================= 5. 自動發布到 Threads =================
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
    imgs = [sanitize_image_url(u) for u in image_urls[:10]]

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
        print(f"✅ [Threads] 第一則引導連結留言發布成功：{p2.get('id')}", flush=True)


# ================= 6. 同步發布多圖輪播到 IG =================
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
    imgs = [sanitize_image_url(u) for u in image_urls[:10]]

    if len(imgs) >= 2:
        print(f"⏳ [IG] 正在建立 {len(imgs)} 張輪播子容器...", flush=True)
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

        print("⏳ [IG] 正在打包輪播主貼文...", flush=True)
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
        print(f"⏳ [IG] 正在建立單圖容器：{imgs[0]}", flush=True)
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
    print(f"✅ [IG] 自動發文成功：{pub_res}", flush=True)


# ================= 7. 雙平台主流程 =================
if __name__ == "__main__":
    check_tokens_health()
    product = get_today_product()
    image_urls = [u.strip() for u in product.get("images", []) if u and u.strip()]

    if not image_urls:
        print(f"⚠️ 項目「{product['name']}」尚未設定圖片網址，本次略過發文，不中斷排程。", flush=True)
        raise SystemExit(0)

    main_text, reply_text = generate_promo_copy(product)
    print(f"📝 本次生成主貼文：\n{main_text}\n------------------", flush=True)

    errors = []

    try:
        post_to_threads(main_text, reply_text, image_urls)
    except Exception as e:
        print(e, flush=True)
        errors.append(str(e))

    try:
        ig_caption = f"{main_text}\n\n👉 點擊主頁簡介連結直接下載 App 或逛逛智慧健康全系列，客製 App 開發也歡迎私訊！"
        post_to_ig(ig_caption, image_urls)
    except Exception as e:
        print(e, flush=True)
        errors.append(str(e))

    if errors:
        raise RuntimeError(" | ".join(errors))
