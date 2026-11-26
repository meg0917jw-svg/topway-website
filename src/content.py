# -*- coding: utf-8 -*-
"""
TOPWAY 佳緯電子 — 網站內容載入器
==========================================
網站文字已改放在 src/content/ 資料夾的 JSON 檔，由網站後台（/admin/）編輯。
一般維護請使用後台，不需要改這個檔案。

本檔負責讀取 JSON，轉成 build.py 使用的格式：
  {"zh": "中文", "en": "English"}  → ("中文", "English")
  {"q":…, "a":…} / {"label":…, "value":…} / {"title":…, "desc":…} → (…, …)
"""
import datetime, glob, json, os

_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "content")
_PAIRS = ({"zh", "en"}, {"q", "a"}, {"label", "value"}, {"title", "desc"})
_ORDER = {frozenset({"zh", "en"}): ("zh", "en"), frozenset({"q", "a"}): ("q", "a"),
          frozenset({"label", "value"}): ("label", "value"), frozenset({"title", "desc"}): ("title", "desc")}


def _conv(v):
    if isinstance(v, dict):
        keys = frozenset(v)
        if keys in _ORDER:
            a, b = _ORDER[keys]
            return (_conv(v[a]), _conv(v[b]))
        return {k: _conv(x) for k, x in v.items()}
    if isinstance(v, list):
        return [_conv(x) for x in v]
    if v is None:
        return ""
    return v


def _load(name):
    with open(os.path.join(_DIR, name), encoding="utf-8") as f:
        return _conv(json.load(f))


def _folder(name):
    return [_load(os.path.relpath(p, _DIR)) for p in sorted(glob.glob(os.path.join(_DIR, name, "*.json")))]


_settings = _load("settings.json")

# 網址優先順序：後台「網站設定」填的正式網域 → Netlify 自動提供的網址 → 預留網址
SITE_URL = (_settings.get("site_url") or os.environ.get("URL") or "https://www.your-domain.com.tw").strip().rstrip("/")
SHOW_SAMPLE_NOTE = bool(_settings.get("show_sample_note"))
# 「最後更新」日期：後台沒填時，自動使用產生網站當天（台灣時間）
UPDATED = _settings.get("updated") or (datetime.datetime.utcnow() + datetime.timedelta(hours=8)).strftime("%Y-%m-%d")

COMPANY = _load("company.json")
UI = _load("ui.json")
HOME = _load("home.json")
WHY = HOME.pop("why")
CATEGORIES = _load("categories.json")["categories"]
PRODUCTS = sorted(_folder("products"), key=lambda p: (p.get("order") or 9999, p["model"]))
SOLUTIONS = _load("solutions.json")["solutions"]
NEWS = sorted(_folder("news"), key=lambda n: n["date"], reverse=True)
ABOUT = _load("about.json")
SUPPORT = _load("support.json")
CONTACT = _load("contact.json")
PRIVACY = _load("privacy.json")

# 後台新增產品時沒填的選填欄位，補上預設值
for _p in PRODUCTS:
    for _k, _v in (("badge", ""), ("image", ""), ("art", "p-box"), ("key", []), ("specs", []), ("apps", []), ("faq", [])):
        if not _p.get(_k):
            _p[_k] = _v

# 隱藏的產品（後台取消勾選「顯示在網站上」）不產生頁面
PRODUCTS = [p for p in PRODUCTS if p.get("published", True)]
NEWS = [n for n in NEWS if n.get("published", True)]

# 解決方案裡推薦的產品若已隱藏或刪除，就自動略過
_live = {p["slug"] for p in PRODUCTS}
for _s in SOLUTIONS:
    _s["products"] = [x for x in (_s.get("products") or []) if x in _live]

# 基本檢查：產品分類一定要存在（錯誤時網站不會更新，舊網站會繼續正常運作）
_cats = {c["slug"] for c in CATEGORIES}
for _p in PRODUCTS:
    if _p.get("cat") not in _cats:
        raise SystemExit(f"錯誤：產品 {_p.get('model')} 的產品分類「{_p.get('cat')}」不存在，請到後台重新選擇分類。")
