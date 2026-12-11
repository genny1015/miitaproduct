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

# ================= 2. 商品與服務資料庫 =================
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
        "role_prompt": "你是一位台灣醫療照護與機能服飾品牌行銷企劃，請為「MiiTA 醫創達 透氣拋棄式隔離衣／防護衣」寫一篇有吸睛標題、像朋友聊天的社群貼文。",
        "opening_rule": "1. 標題後的第一段直接用台灣日常情境、年末出國搭機／演唱會人潮或「醫院陪病怕悶熱」的真實吐槽抓眼球，不要一上來就硬推產品。",
        "middle_rule": "2. 中間自然帶出 MiiTA 隔離衣「透氣不悶汗、防潑水阻隔、單件獨立包裝好攜帶」的優勢，用詞務實合規，絕不誇大醫療療效（勿寫 100% 殺菌或完全防病毒）。",
        "fallback_copies": [
            "【進出醫院或搭長途飛機，隨身包多塞這一樣超安心】\n\n最近年底出國人潮多，跑醫院陪病或看診也怕人擠人。以前穿傳統防護衣真的像穿雨衣一樣悶到爆汗，後來換成「MiiTA 透氣拋棄式隔離衣」，輕量透氣又防潑水，單件獨立包裝放包包完全不佔位。你出門隨身包裡最不能少哪一樣？ #陪病日常 #出國必備",
            "【陪病一整天已經夠累了，別讓悶熱防護衣再消耗體力】\n\n陪家人看診或跑醫院，體力跟精神其實都很消耗。多一件輕量透氣的防護衣，阻隔飛沫跟接觸也少一點心理壓力，穿脫順手、用完即丟超省事。最近有去醫院或搭車出門的朋友，會特別注意這些小細節嗎？ #陪病日常 #居家照護",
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
        "role_prompt": "你是一位台灣日常穿搭與怕冷族心聲的社群企劃，請為「MiiTA 醫創達 遠紅外線熱感衣」寫一篇有吸睛標題、生活感十足的貼文。",
        "opening_rule": "1. 標題後的第一段用「被窩裡腳底像冰塊」、「早晚溫差大不知道怎麼穿」的真實日常共鳴開場。",
        "middle_rule": "2. 中間自然帶出這件「遠紅外線熱感衣」為什麼跟一般發熱衣不同（白天打底、晚上可直接當睡衣，台灣製造溫和蓄熱不悶汗）。",
        "fallback_copies": [
            "【躲進被窩腳底還是像冰棒？試試把這件直接當暖睡衣】\n\n有沒有人跟我一樣，明明蓋了厚棉被，半夜腳底還是冰到睡不著？後來直接把「MiiTA 遠紅外線熱感衣」當暖睡衣穿，台灣製造、溫和蓄熱又不悶汗，白天穿出門當打底也很俐落，一件抵兩件超省事。你睡覺時也是手腳冰冷派嗎？ #手腳冰冷 #保暖穿搭",
            "【台灣早晚溫差大，不想穿成米其林就靠這件打底】\n\n早上出門冷颼颼、中午進室內又怕流汗。這件遠紅外線熱感衣輕薄親膚不會臃腫，白天打底、晚上直接當居家睡衣都很舒服，男女同款還能順便幫家人備一件。大家最近換季最怕冷還是最怕悶？ #發熱衣推薦 #台灣製造",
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
        "role_prompt": "你是一位講話誠實、有生活感又懂現代人數位與居家習慣的品牌企劃，請為「MiiTA 日本研發設計 電磁波防護背心」寫一篇有吸睛標題、接地氣不浮誇的社群貼文。",
        "opening_rule": "1. 標題後的第一段從現代人「每天盯電腦、滑手機、用氣炸鍋／微波爐／電磁爐」或「孕期與居家日常」的真實場景切入，語氣自然不說教。",
        "middle_rule": "2. 中間自然帶出布料通過工研院檢測 43dB（約 99%）、無化學添加與現貨花色尺寸（灰黑千鳥格紋 M、紅藍格紋 L、深藍綠格紋 M），並客觀說明物理防護原理與搭配距離使用，絕不宣稱 100% 完全隔絕或誇大療效。",
        "fallback_copies": [
            "【每天對著電腦跟廚房家電好幾小時，你有幫身體多留一層緩衝嗎？】\n\n仔細想想，現在不管上班用 AI 還是回家滑手機，一天跟螢幕和電器待在一起的時間真的超長。「MiiTA 日本研發設計 電磁波防護背心」布料通過工研院檢測（43dB / 約 99% 屏蔽效能），無色無味無化學添加，穿起來像日系背心一樣自然。提醒一下，電磁波會折射繞射，穿戴防護再搭配拉開家電距離更實在，現貨有灰黑千鳥格紋(M)、紅藍格紋(L)、深藍綠格紋(M)。你每天盯螢幕最久是哪個時段？ #上班族日常 #居家好物",
            "【日系背心剪裁＋工研院檢測布料，下廚或辦公穿都超自然】\n\n備孕、孕期或是平常愛下廚用電磁爐、微波爐的朋友，很多人會在意日常環境的累積暴露。這件背心有前片雙口袋跟日系滾邊設計，居家或辦公穿都滿自在，現貨三色可選。大家平常下廚或工作時會特別留意跟電器的距離嗎？ #孕期日常 #生活保健",
        ],
    },
    "ios_app_dev": {
        "name": "MiiTA 智慧健康 App 系列與原生 iOS 開發",
        "url": "https://miitamed.com/%e6%99%ba%e6%85%a7%e5%81%a5%e5%ba%b7-app-%e7%b3%bb%e5%88%97/",
        "images": [
            "https://miitamed.com/wp-content/uploads/796971932015.jpg",
            "https://miitamed.com/wp-content/uploads/%E6%88%AA%E5%9C%96-2026-11-21-%E4%B8%8B%E5%8D%882.19.01.png",
            "https://miitamed.com/wp-content/uploads/1024x1024bb.png",
            "https://miitamed.com/wp-content/uploads/kidney-icon1.jpeg",
            "https://miitamed.com/wp-content/uploads/%E8%A1%A3%E6%90%AD.jpeg",
            "https://miitamed.com/wp-content/uploads/d16f80a1-fe30-4daa-8c67-2057a14e32df.png",
        ],
        "target_audience": "診所與衛教團隊、健康管理品牌、研究計畫團隊、想做輕量 iOS App 的創業者",
        "search_tags": ["#iOS開發", "#智慧健康", "#App開發", "#健康管理", "#創業日常"],
        "selling_points": [
            "實踐大學創新育成中心進駐團隊打造「黑熊減脂」、「熊愛你」等 iOS 健康生活 App，另有「愛腎寶」、「衣搭」、「萌寵」持續開發中",
            "採用 Apple 原生 SwiftUI 開發，重視操作直覺、療癒視覺與本機隱私保護，避免繁瑣難懂的介面",
            "提供診所衛教、研究驗證或品牌輕量 iOS App 客製開發與原型製作，省去龐大外包層層成本",
        ],
        "angles": [
            "想幫診所、衛教計畫或品牌做一款好用的 iOS 健康紀錄小工具，但傳統軟體外包動輒十幾二十萬起跳讓人卻步",
            "從「黑熊減脂」、「熊愛你」到「愛腎寶、衣搭、萌寵」，用可愛直覺的原生 iOS 介面把日常健康與生活記錄變輕鬆",
            "有 App 想法卻卡在概念原型或不知道怎麼把點子做成能實機測試的 iOS 版本，育成中心團隊提供高 CP 值輕量開發支援",
        ],
        "role_prompt": "你是一位兼具健康管理背景與原生 iOS 開發實戰的數位健康企劃，請為「MiiTA 智慧健康 App 系列與原生 iOS 開發」寫一篇有吸睛標題、貼近現代人「怕麻煩、立新目標又怕外包貴」心聲的社群貼文。",
        "opening_rule": "1. 標題後的第一段用「減脂／喝水新目標下載 App 三天就放棄」或「腦中閃過一個 App 好點子，一問外包報價直接冷掉」的真實痛點開場。",
        "middle_rule": "2. 中間自然帶出 MiiTA 智慧健康 App 系列（黑熊減脂、熊愛你等）與原生 iOS 客製開發，語氣親切務實、不吹噓。",
        "fallback_copies": [
            "【為什麼很多健康 App 下載三天就被冷凍？因為介面太像寫考卷了！】\n\n大家規劃健康新目標時，是不是也常熱血下載一堆紀錄軟體，結果填資料太繁瑣秒放棄？我們做「黑熊減脂」、「熊愛你」這類 iOS App 時，堅持把流程做得輕鬆療癒，也同時幫診所衛教、品牌或研究團隊做輕量 iOS 客製開發。你手機裡最容易半途而廢的是哪一種 App？ #智慧健康 #iOS開發",
            "【腦中有個實用的 App 點子，卻被十幾萬外包報價勸退嗎？】\n\n每次想到一個能幫客戶或病友解決痛點的小工具，一查軟體公司報價動輒十幾二十萬起跳，瞬間讓人決定先放著。MiiTA 育成中心進駐團隊自己開發健康生活類 iOS 應用，也提供高 CP 值的輕量 iOS 原型與開發支援，讓好點子更快落地。你手邊也有想做出來的 App 想法嗎？ #App開發 #創業日常",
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
        "role_prompt": "你是一位懂家庭照護心境、講話溫暖不煽情的台灣品牌企劃，請為「MiiTA 醫創達 隱藏式尿袋褲」寫一篇有吸睛標題、有生活溫度且尊重尊嚴的社群貼文。",
        "opening_rule": "1. 標題後的第一段從「家人出門散步或回診時，想穿得體面自在卻怕管線外露、提袋麻煩」的日常處境切入，語氣溫柔尊重。",
        "middle_rule": "2. 中間自然介紹「MiiTA 隱藏式尿袋褲」外觀像一般休閒長褲、內建專屬收納與排空動線，讓使用者體面出門、照顧者也更省力。",
        "fallback_copies": [
            "【不想再拿外套遮遮掩掩，一件褲子讓長輩體面出門散步】\n\n天氣好的時候，誰不想出門走走、曬曬太陽或跟老朋友聊聊天？但對帶著引流袋的長輩或術後家人來說，出門往往得多顧慮很多。「MiiTA 隱藏式尿袋褲」把收納跟排空動線藏在像一般休閒褲的版型裡，少一點遮掩的尷尬，多一點出門的自在。家裡有遇過類似照護狀況的朋友，最在意哪個小細節？ #居家照護 #照顧者日常",
            "【照顧家人的辛苦，很多都藏在每天整理管線的小動作裡】\n\n一件順手好穿、外觀自然的隱藏式尿袋褲，能讓回診、復健跟居家活動都少一點折騰，不用怕拉扯也不尷尬。你覺得對居家照護來說，什麼設計最能幫上忙？ #術後照護 #長照輔具",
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
        "role_prompt": "你是一位貼近家庭照護現場、語氣真誠自然的台灣品牌企劃，請為「MiiTA 醫創達 隱藏式腿帶」寫一篇有吸睛標題、有共鳴又實用的社群貼文。",
        "opening_rule": "1. 標題後的第一段用「走路怕滑落、坐下怕拉扯、勒太緊又怕留紅印」這類真實使用感受切入，讓人一眼看懂痛點。",
        "middle_rule": "2. 中間自然介紹「MiiTA 隱藏式腿帶」如何穩固貼合、親膚透氣且能完美隱藏於褲管內，兼顧安全與生活尊嚴。",
        "fallback_copies": [
            "【最怕「不夠緊會滑落、太緊又勒腿」？照護固定其實可以更溫柔】\n\n走沒幾步就得低頭調整固定帶真的很累人。「MiiTA 隱藏式腿帶」用親膚透氣的彈性材質貼合腿部固定，藏在褲管裡低調又穩固，日常走動或回診出門都安心不少。照顧或使用這類輔具時，你最希望改善什麼？ #居家照護 #銀髮生活",
            "【少一點拉扯感，長輩出門散步或復健就多一分踏實】\n\n很多時候讓照護日常變輕鬆的，不是什麼大工程，而是一條不會勒肉、不會亂跑的固定帶，讓家人活動時更自在有尊嚴。大家平常會怎麼挑選貼身照護用品？ #術後照護 #長照資源",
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
        "role_prompt": "你是一位熱愛咖啡生活、懂器材手感與風味細節的質感企劃，請為「咖啡職人晃行產品 TCS-22 純鈦杯測匙」寫一篇有吸睛標題、像咖啡同好聊天的社群貼文。",
        "opening_rule": "1. 標題後的第一段從「週末早晨手沖／杯測好豆子，最怕湯匙帶出淡淡金屬味出戲」切入，像同好聊天。",
        "middle_rule": "2. 中間自然帶出「TCS-22 純鈦杯測匙」純鈦無異味、輕量順手、耐酸鹼好保養的職人級細節。",
        "fallback_copies": [
            "【好不容易買到喜歡的精品豆，別讓湯匙的金屬味搶走風采 ☕】\n\n週末想好好喝杯咖啡、安靜放空一下，結果湯匙一舀卻好像多了一股說不出的鐵味，瞬間出戲。換成「TCS-22 純鈦杯測匙」之後，純鈦無異味、拿起來又輕又順手，不管杯測還是日常試味都滿乾淨的。你今天喝的是哪一支豆子？ #手沖咖啡 #咖啡日常",
            "【咖啡控的小執著：順手的純鈦器具，讓每天沖咖啡更有儀式感】\n\n喜歡玩咖啡器材的人都知道，純鈦材質耐酸鹼、好清洗又不殘留咖啡油脂氣味，用起來輕鬆沒負擔。大家手邊最常用哪種湯匙或器具喝咖啡？ #精品咖啡 #咖啡器具",
        ],
    },
}

# ================= 3. 一週七天混搭排程對照表（每天 3 種依週次輪替） =================
# ios_app_dev 納入 星期一(0)、星期二(1)、星期四(3)、星期六(5)、星期日(6)
WEEKDAY_SCHEDULE = {
    0: ["ios_app_dev", "protective_sale", "heartwear"],       # 星期一
    1: ["heartwear", "ios_app_dev", "emf_vest"],              # 星期二
    2: ["emf_vest", "protective_sale", "unipant"],            # 星期三
    3: ["ios_app_dev", "unipant", "miita_leg_bag"],           # 星期四
    4: ["unipant", "miita_leg_bag", "heartwear"],             # 星期五
    5: ["miita_leg_bag", "ios_app_dev", "protective_sale"],   # 星期六
    6: ["scs_304_2", "ios_app_dev", "emf_vest"],              # 星期日
}

STABLE_MODELS = ["gemini-2.5-flash", "gemini-2.5-flash-lite"]


def sanitize_image_url(url: str) -> str:
    """確保圖片網址中的非 ASCII 字元皆正確編碼，避免外部平台抓取失敗"""
    return quote(url.strip(), safe=":/?=&%#")


# ================= 4. 熱搜抓取與季節氛圍 =================
def fetch_google_trends_tw(limit: int = 8) -> list[str]:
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
        print(f"⚠️ Google Trends 抓取略過（改用季節生活話題）：{e}", flush=True)
        return []


def get_season_context(now_tw: datetime) -> str:
    """依台灣月份提供當下季節與生活氛圍提示"""
    m = now_tw.month
    if m in (12, 1, 2):
        return "台灣冬季／歲末年初氛圍：早晚溫差大、手腳容易冰冷、年末聚餐與旅遊人潮多、大家開始規劃年度新目標與健康自律。"
    if m in (3, 4, 5):
        return "台灣春夏交替氛圍：天氣忽冷忽熱、換季穿搭與體力調節常被討論、生活節奏步入正軌。"
    if m in (6, 7, 8):
        return "台灣夏季高溫氛圍：室內冷氣房與戶外溫差大、容易流汗或覺得累、清爽飲食與補水話題熱門。"
    return "台灣秋季入冬氛圍：秋老虎與涼意交錯、早晚添衣與保健養生話題漸熱。"


def check_tokens_health():
    """檢查 Threads Token 是否有效，於日誌發出提醒"""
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
    print(f"🗓️ 台灣時間：{now_tw:%Y-%m-%d %H:%M}（{day_label}，第 {iso_week} 週）→ 今日輪值項目：{product['name']}（候選池：{candidates}）", flush=True)
    return product


# ================= 5. 生成「吸睛標題 ＋ 生活化主貼文（無連結）」＋「第一則留言（連結）」 =================
def generate_promo_copy(product: dict) -> tuple[str, str]:
    now_tw = datetime.now(ZoneInfo("Asia/Taipei"))
    _, iso_week, iso_weekday = now_tw.isocalendar()
    day_label = WEEKDAY_NAMES[now_tw.weekday()]
    season_hint = get_season_context(now_tw)

    hot_trends = fetch_google_trends_tw(limit=8)
    trends_line = "、".join(hot_trends) if hot_trends else "AI 工具應用、年末跨年規劃、健康自律、保暖穿搭"

    angles = product["angles"]
    angle = angles[(iso_week + iso_weekday) % len(angles)]
    points_text = "\n".join(f"- {p}" for p in product["selling_points"])
    tags_text = "、".join(product["search_tags"])

    prompt = f"""
{product["role_prompt"]}

【發文時間背景】：台灣時間 {now_tw:%Y/%m/%d}（{day_label}）
【當下生活與季節氛圍】：{season_hint}
【今日台灣即時熱搜關鍵字參考】：{trends_line}
【目標受眾】：{product["target_audience"]}
【本次主打切角】：{angle}
【核心賣點】：
{points_text}

【撰寫規則（請嚴格遵守）】：
0. **第一行必須加上吸睛標題**：用全形方括號包起來，例如【為什麼很多健康 App 下載三天就被冷凍？】或【躲進被窩腳底還是像冰棒？】，標題要讓人滑過去時想點開看，空一行後再寫正文。
{product["opening_rule"]}
{product["middle_rule"]}
3. **熱搜與生活化結合原則**：參考上方「今日台灣即時熱搜關鍵字」與「當下生活氛圍」，如果熱搜裡有跟科技／AI、旅遊／演唱會、天氣／健康、生活日常相關的話題，請自然融入語境或借用社會流行節奏；如果熱搜都是無關的政治或八卦新聞，則改用當下季節生活共鳴切入，**千萬不要硬湊或生硬提及無關人物事件**。
4. 「絕對不要」在主貼文中放任何網址或 http 連結（連結會放在第一則留言，避免社群演算法降觸及）。
5. 結尾用一句自然、輕鬆的問句邀請大家留言分享，並從【{tags_text}】中挑選 2 個最精準的標籤放在文末。
6. 含標題總字數控制在 140~210 個繁體中文字，台灣自然口語、溫暖真誠。直接輸出貼文內容（第一行即為【標題】），不要輸出任何解釋或前言。
"""
    reply_text = f"想了解「{product['name']}」的完整介紹、應用案例與合作細節，可以直接點這裡逛逛 👇\n{product['url']}"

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

    print("ℹ️ Gemini 暫時忙碌，啟用無連結高觸及備用文案。", flush=True)
    fallback = product["fallback_copies"][(iso_week + iso_weekday) % len(product["fallback_copies"])]
    return fallback, reply_text


# ================= 6. 自動發布到 Threads（主貼文無連結 ＋ 第一則留言放連結） =================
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
        print(f"✅ [Threads] 第一則連結留言發布成功：{p2.get('id')}", flush=True)


# ================= 7. 同步發布多圖輪播到 IG =================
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


# ================= 8. 雙平台主流程 =================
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

    # 1. 發布到 Threads（主貼文無連結高觸及 ＋ 第一則留言放連結）
    try:
        post_to_threads(main_text, reply_text, image_urls)
    except Exception as e:
        print(e, flush=True)
        errors.append(str(e))

    # 2. 同步發布到 IG（引導點擊主頁連結或私訊洽詢）
    try:
        ig_caption = f"{main_text}\n\n—\n想了解完整資訊與合作方式，請點擊主頁簡介連結逛逛（機構／團購或專案需求也歡迎私訊洽詢）👆"
        post_to_ig(ig_caption, image_urls)
    except Exception as e:
        print(e, flush=True)
        errors.append(str(e))

    if errors:
        raise RuntimeError(" | ".join(errors))
