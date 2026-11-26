# TOPWAY 佳緯電子官網（SEO / GEO 版，含中文後台）

## 一般維護人員
打開「網站網址/admin/」，用 GitHub 帳號登入中文後台，修改後按「發布」，約 1–2 分鐘網站自動更新。
不需要碰任何程式或 HTML。完整步驟請看「維護手冊與上線步驟」文件。

## 資料夾
- `netlify.toml`：Netlify 自動部署設定（build：`python3 src/build.py`，發布資料夾：`site`）
- `src/content/`：所有網站文字（JSON，後台編輯的就是這些檔案）
  - `products/`、`news/`：每個產品／每則新聞一個檔案
  - `settings.json`：正式網域、示範資料提示、最後更新日期
- `src/admin/`：後台（Decap CMS）。`config.yml` 由 `src/tools/make_cms_config.py` 產生，請改產生器不要直接改
- `src/assets/`：樣式、圖示、Logo；`uploads/` 是後台上傳的照片
- `src/content.py`：讀取 JSON 的載入器；`src/build.py`：網站產生器（只用 Python 標準函式庫）
- `site/`：產生出的網站（Netlify 會自動產生，不放進 GitHub）

## 在自己電腦產生網站
```
python3 src/build.py
```

## 網址設定
優先順序：後台「網站設定 → 正式網域」→ Netlify 自動提供的網址（環境變數 URL）→ 預留網址。
還沒有網域時留空即可，canonical / sitemap 會自動使用 netlify.app 網址。

## 在本機測試後台（工程人員）
```
npx decap-server            # 在專案根目錄執行
python3 -m http.server -d site 8080
# 開 http://localhost:8080/admin/ ，按「登入」即可直接編輯本機檔案
```

## 上線前仍需處理
1. 產品、規格、新聞換成真實資料，然後在後台取消「示範資料」提示
2. 確認公司英文名稱、填入公司 Email
3. Netlify 開啟表單偵測（Forms → Enable form detection）並設定通知信箱
4. 上線後到 Google Search Console 與 Bing Webmaster Tools 提交 `sitemap.xml`
5. 建立 Google 商家檔案，地址、電話與網站完全一致
