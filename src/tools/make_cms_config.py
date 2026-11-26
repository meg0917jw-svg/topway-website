# -*- coding: utf-8 -*-
"""
產生網站後台設定檔 src/admin/config.yml（給工程人員用，一般維護人員不需要執行）。
用法：  python3 src/tools/make_cms_config.py
修改後台欄位名稱或說明時改這個檔案，再執行一次。
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
CONTENT = os.path.join(SRC, "content")

# ←← 改成你的 GitHub 帳號/儲存庫名稱
REPO = "meg0917jw-svg/topway-website"
BRANCH = "main"

SLUG_RULE = ["^[a-z0-9]+(-[a-z0-9]+)*$", "只能用英文小寫、數字和 -（例如 tw-box-520）"]
SLUG_HINT = "網址名稱，例如 tw-box-520 → /products/tw-box-520.html。只能用英文小寫、數字和 -。上線後請不要修改，否則舊網址會失效。"

# 每個欄位代號的中文名稱與說明（label, hint）
LABELS = {
    "title": ("網頁標題", "顯示在 Google 搜尋結果與瀏覽器分頁上，中文建議 35 字以內。"),
    "desc": ("網頁描述", "Google 搜尋結果標題下方的說明文字，建議 80–150 字。"),
    "h1": ("頁面大標題", "每頁只有一個大標題，請直接寫出這頁的主題。"),
    "lede": ("大標題下方說明", ""),
    "eyebrow": ("大標題上方小字（英文）", ""),
    "answer": ("開頭摘要", "第一句直接回答「這是什麼」，Google 與 AI 搜尋最常引用這一段。"),
    "cat_title": ("「產品分類」區塊標題", ""), "cat_desc": ("「產品分類」區塊說明", ""),
    "feat_title": ("「精選產品」區塊標題", ""),
    "sol_title": ("「產業解決方案」區塊標題", ""), "sol_desc": ("「產業解決方案」區塊說明", ""),
    "why_title": ("「為什麼選擇佳緯」區塊標題", ""), "why_desc": ("「為什麼選擇佳緯」區塊說明", ""),
    "news_title": ("「最新消息」區塊標題", ""),
    "why": ("選擇佳緯的理由（4 項）", ""),
    "mission_h": ("「理念」小標題", ""), "mission": ("理念內容", ""),
    "facts_h": ("「公司資訊」小標題", ""),
    "rma_h": ("「維修流程」小標題", ""), "rma": ("維修流程步驟", "依順序列出，可新增或刪除步驟。"),
    "faq": ("常見問題", "每一題請用完整句子回答，AI 搜尋會直接引用。"),
    "form_h": ("表單標題", ""), "f_name": ("表單：姓名", ""), "f_company": ("表單：公司名稱", ""),
    "f_email": ("表單：Email", ""), "f_phone": ("表單：電話", ""), "f_topic": ("表單：詢問類別", ""),
    "topics": ("詢問類別選項", ""), "f_msg": ("表單：需求說明", ""), "f_send": ("表單：送出按鈕", ""),
    "f_ok": ("送出後感謝頁標題", ""), "thanks_msg": ("送出後感謝頁說明", ""),
    "body": ("內容段落", ""),
    # company
    "name": ("公司全名", ""), "short": ("公司簡稱", ""), "affiliate": ("關係企業", ""),
    "tel": ("電話", "格式：+886-2-xxxx-xxxx"), "fax": ("傳真", ""), "email": ("公司 Email", "會顯示在聯絡頁，可留空。"),
    "tax_id": ("統一編號", ""), "street": ("地址：路名門牌", ""), "district": ("地址：區", ""),
    "city": ("地址：縣市", ""), "postal": ("郵遞區號", ""), "country": ("國家代碼", "台灣請填 TW"),
    "full_addr": ("完整地址", "要和 Google 商家檔案上的地址完全一致。"),
}
UI_LABELS = {
    "home": "選單：首頁", "products": "選單：產品", "solutions": "選單：解決方案", "support": "選單：支援服務",
    "about": "選單：關於", "contact": "選單：聯絡我們", "news": "選單：新聞與活動", "quote": "按鈕：詢價",
    "overview": "文字：總覽", "learn": "連結：了解更多", "view_all": "連結：查看全部", "specs": "標題：產品規格",
    "faq": "標題：常見問題", "applications": "標題：應用領域", "related": "標題：相關產品", "recommended": "標題：推薦產品",
    "updated": "文字：最後更新", "in_category": "標題：此分類產品", "no_product": "分類沒有產品時的說明",
    "download_ds": "按鈕：索取規格書", "privacy": "連結：隱私權政策", "sample": "頁尾：示範資料提示",
    "cta_title": "頁面底部洽詢區：標題", "cta_desc": "頁面底部洽詢區：說明", "skip": "無障礙：跳到主要內容",
    "menu": "無障礙：選單", "tel": "文字：電話", "fax": "文字：傳真", "addr": "文字：地址", "taxid": "文字：統一編號", "email": "文字：Email",
}

ART = [{"label": "主機盒", "value": "p-box"}, {"label": "主機板", "value": "p-board"},
       {"label": "觸控平板", "value": "p-panel"}, {"label": "閘道器", "value": "p-gw"}]
ICON = [{"label": "主機板", "value": "board"}, {"label": "電腦", "value": "pc"}, {"label": "AI 晶片", "value": "ai"},
        {"label": "平板", "value": "panel"}, {"label": "連網", "value": "iot"}, {"label": "客製化", "value": "custom"}]


def lab(key):
    return LABELS.get(key, (key, ""))


def with_hint(f, hint):
    if hint:
        f["hint"] = hint
    return f


def bi(name, label, hint="", long=False, required=True):
    w = "text" if long else "string"
    return with_hint({"name": name, "label": label, "widget": "object", "collapsed": False, "summary": "{{fields.zh}}",
                      "fields": [{"name": "zh", "label": "中文", "widget": w, "required": required},
                                 {"name": "en", "label": "English", "widget": w, "required": required}]}, hint)


def bilist(name, label, hint="", long=False):
    w = "text" if long else "string"
    return with_hint({"name": name, "label": label, "widget": "list", "summary": "{{fields.zh}}",
                      "fields": [{"name": "zh", "label": "中文", "widget": w}, {"name": "en", "label": "English", "widget": w}]}, hint)


def pairlist(name, label, a, alabel, b, blabel, hint="", long_b=True):
    return with_hint({"name": name, "label": label, "widget": "list", "summary": "{{fields." + a + ".zh}}",
                      "fields": [bi(a, alabel), bi(b, blabel, long=long_b)]}, hint)


def string(name, label, hint="", required=True, **kw):
    return with_hint(dict({"name": name, "label": label, "widget": "string", "required": required}, **kw), hint)


def is_bi(v):
    return isinstance(v, dict) and set(v) == {"zh", "en"}


def longish(v):
    return max(len(v["zh"]), len(v["en"]) / 2) > 40


def infer(key, v, labels=None):
    """依照現有資料自動決定欄位樣式。"""
    label, hint = (labels[key], "") if labels and key in labels else lab(key)
    if is_bi(v):
        return bi(key, label, hint, long=longish(v))
    if isinstance(v, list) and v and is_bi(v[0]):
        return bilist(key, label, hint, long=any(longish(x) for x in v))
    if isinstance(v, list) and v and set(v[0]) == {"q", "a"}:
        return pairlist(key, label, "q", "問題", "a", "回答", hint)
    if isinstance(v, list) and v and set(v[0]) == {"title", "desc"}:
        return pairlist(key, label, "title", "標題", "desc", "說明", hint)
    if isinstance(v, str):
        return string(key, label, hint, required=False)
    raise ValueError(key)


def page_file(name, label, fname, labels=None):
    with open(os.path.join(CONTENT, fname), encoding="utf-8") as f:
        data = json.load(f)
    return {"name": name, "label": label, "file": "src/content/" + fname,
            "fields": [infer(k, v, labels) for k, v in data.items()]}


DATE = {"widget": "datetime", "format": "YYYY-MM-DD", "date_format": "YYYY-MM-DD", "time_format": False, "picker_utc": True}
NOPREVIEW = {"preview": False}

products = {
    "name": "products", "label": "產品", "label_singular": "產品", "description": "新增、修改或隱藏產品。存檔後約 1–2 分鐘網站會自動更新。",
    "folder": "src/content/products", "extension": "json", "format": "json", "create": True, "delete": True,
    "slug": "{{fields.slug}}", "identifier_field": "model", "summary": "{{model}}｜{{fields.kind.zh}}",
    "sortable_fields": ["order", "model"], "editor": NOPREVIEW,
    "fields": [
        {"name": "published", "label": "顯示在網站上", "widget": "boolean", "default": True, "hint": "取消勾選可暫時隱藏這個產品，不用刪除。"},
        string("model", "型號", "例如 TW-BOX-510"),
        string("slug", "網址代碼", SLUG_HINT, pattern=SLUG_RULE),
        {"name": "cat", "label": "產品分類", "widget": "relation", "collection": "catalog", "file": "categories",
         "search_fields": ["categories.*.name.zh"], "value_field": "categories.*.slug", "display_fields": ["categories.*.name.zh"]},
        bi("kind", "產品類型", "例如：無風扇嵌入式電腦"),
        {"name": "order", "label": "排列順序", "widget": "number", "value_type": "int", "default": 100,
         "hint": "數字小的排前面，例如 10、20、30。"},
        string("badge", "角標", "例如 NEW，不需要請留空。", required=False),
        {"name": "image", "label": "產品照片", "widget": "image", "required": False, "choose_url": False,
         "media_library": {"config": {"max_file_size": 800000}},
         "hint": "建議白底、橫式 4:3、JPG 或 WebP、800 KB 以下。沒放照片會顯示下面選的插圖。"},
        {"name": "art", "label": "沒有照片時的插圖", "widget": "select", "options": ART, "default": "p-box"},
        bi("summary", "產品簡介", "第一句請直接說明「型號 + 是什麼產品 + 最大特點」，Google 和 AI 搜尋會引用。", long=True),
        bilist("key", "產品特色", "3–5 點重點，第一點會出現在網頁標題。"),
        pairlist("specs", "規格表", "label", "項目", "value", "內容", long_b=False),
        bilist("apps", "應用領域"),
        pairlist("faq", "常見問題", "q", "問題", "a", "回答", LABELS["faq"][1]),
    ],
}

news = {
    "name": "news", "label": "新聞與活動", "label_singular": "消息", "description": "最新的消息會自動排在最上面，首頁顯示最新 3 則。",
    "folder": "src/content/news", "extension": "json", "format": "json", "create": True, "delete": True,
    "slug": "{{year}}-{{month}}-{{day}}-{{hour}}{{minute}}{{second}}", "identifier_field": "date",
    "summary": "{{date}}｜{{fields.title.zh}}", "sortable_fields": ["date"], "editor": NOPREVIEW,
    "fields": [
        {"name": "published", "label": "顯示在網站上", "widget": "boolean", "default": True},
        dict({"name": "date", "label": "日期"}, **DATE),
        {"name": "type", "label": "類型", "widget": "select", "default": "press",
         "options": [{"label": "公司新聞 / 產品", "value": "press"}, {"label": "活動 / 展覽", "value": "ev"}]},
        bi("tag", "標籤文字", "例如：公司新聞、產品、活動"),
        bi("title", "標題"),
        bi("body", "內容", long=True),
    ],
}

catalog = {
    "name": "catalog", "label": "產品分類與解決方案", "editor": NOPREVIEW, "files": [
        {"name": "categories", "label": "產品分類", "file": "src/content/categories.json", "fields": [
            {"name": "categories", "label": "產品分類", "widget": "list", "summary": "{{fields.name.zh}}", "fields": [
                string("slug", "網址代碼", SLUG_HINT, pattern=SLUG_RULE),
                {"name": "icon", "label": "圖示", "widget": "select", "options": ICON},
                bi("name", "分類名稱"), bi("short", "一句話說明"),
                bi("answer", "開頭摘要", LABELS["answer"][1], long=True),
                bilist("subs", "子分類"),
            ]}]},
        {"name": "solutions", "label": "解決方案", "file": "src/content/solutions.json", "fields": [
            {"name": "solutions", "label": "解決方案", "widget": "list", "summary": "{{fields.name.zh}}", "fields": [
                string("slug", "網址代碼", SLUG_HINT, pattern=SLUG_RULE),
                {"name": "art", "label": "插圖", "widget": "select", "options": ART},
                bi("name", "產業名稱"), bi("h1", "頁面大標題", long=True),
                bi("answer", "開頭摘要", LABELS["answer"][1], long=True),
                bi("challenge", "客戶面臨的問題", long=True),
                bilist("points", "方案重點"),
                {"name": "products", "label": "推薦產品", "widget": "relation", "collection": "products", "multiple": True,
                 "search_fields": ["model"], "value_field": "slug", "display_fields": ["model"]},
            ]}]},
    ]}

pages = {"name": "pages", "label": "頁面文字", "editor": NOPREVIEW, "files": [
    page_file("home", "首頁", "home.json"),
    page_file("about", "關於佳緯", "about.json"),
    page_file("support", "技術支援", "support.json"),
    page_file("contact", "聯絡我們", "contact.json"),
    page_file("privacy", "隱私權政策", "privacy.json"),
]}

settings = {"name": "settings", "label": "公司資料與網站設定", "editor": NOPREVIEW, "files": [
    page_file("company", "公司資料（電話、地址）", "company.json"),
    {"name": "settings", "label": "網站設定", "file": "src/content/settings.json", "fields": [
        string("site_url", "正式網域", "例如 https://www.topway.com.tw（開頭要有 https://，結尾不要加 /）。還沒有網域請留空，會自動使用 Netlify 網址。", required=False),
        {"name": "show_sample_note", "label": "頁尾顯示「示範資料」提示", "widget": "boolean", "default": True,
         "hint": "產品與新聞都換成真實資料後，請取消勾選。"},
        dict({"name": "updated", "label": "內容最後更新日期", "required": False,
              "hint": "留空會自動使用網站更新當天的日期。"}, **DATE),
    ]},
    page_file("ui", "按鈕與選單文字（進階）", "ui.json", labels=UI_LABELS),
]}

config = {
    "backend": {"name": "github", "repo": REPO, "branch": BRANCH,
                "commit_messages": {"create": "新增 {{collection}}：{{slug}}", "update": "修改 {{collection}}：{{slug}}",
                                    "delete": "刪除 {{collection}}：{{slug}}", "uploadMedia": "上傳圖片 {{path}}",
                                    "deleteMedia": "刪除圖片 {{path}}"}},
    "locale": "zh_Hant",
    "logo_url": "/assets/logo.png",
    "media_folder": "src/assets/uploads",
    "public_folder": "/assets/uploads",
    "slug": {"encoding": "ascii", "clean_accents": True, "sanitize_replacement": "-"},
    "local_backend": True,  # 只在工程人員自己電腦 (localhost) 測試時使用，正式網站不受影響
    "collections": [products, news, catalog, pages, settings],
}

out = os.path.join(SRC, "admin", "config.yml")
with open(out, "w", encoding="utf-8") as f:
    f.write("# 此檔由 src/tools/make_cms_config.py 自動產生，請勿直接修改。\n")
    f.write(json.dumps(config, ensure_ascii=False, indent=2) + "\n")
print("OK:", out)
