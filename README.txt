【原始檔位置】這個分支（source）就是網站原始檔；網站本身在 main 分支。
修改流程：改 tabs/*.md 或 site_src → 建置 → 把輸出複製到 main 分支 → 推上 GitHub。
建置：TABS_DIR=tabs PREV_SITE=<main 分支的資料夾> python3 site_src/build.py（輸出到 /home/claude/site）
兩個分支都要推，原始檔和網站才會一致。

噗嚨共勇闖埃及 網站原始檔
- tabs/v2_*.md：每頁內容（Markdown）
- site_src/build.py：讀 tabs/ 產生網站（原本路徑 /mnt/user-data/outputs/tabs → /home/claude/site）
- site_src/*.json / *.py / style.css / app.js / sw.js / asmap.jpg smmap.jpg phmap.jpg
- 部署：把產生的網站檔案推到 GitHub Sensen-520/egypt-2027 的 main 分支（GitHub Pages）
- 建置指令：TABS_DIR=src/tabs PREV_SITE=<舊網站資料夾> python3 src/site_src/build.py（PREV_SITE 用來沿用舊網站裡的自拍照片，找不到 .tmp_claude 原圖時用）
- 鳥瞰圖：asmap/phmap/smmap/gzmap/krmap/lxmap（盧克索神廟）/htmap（哈特謝普蘇特）/dnmap（丹德拉）.jpg
- 墓室平面圖：site_src/plans.py 產生 site_src/pl_*.svg（改圖後重跑）

長輩版（/home/）：改 home_src/content.py，跑 python3 home_src/build_home.py <已建好的網站> <main 分支>/home，再推 main。
