name: Cập nhật nhạc mới và đăng trang

on:
  schedule:
    - cron: "0 */6 * * *"   # mỗi 6 giờ (giờ UTC)
  push:
    branches: [main]        # khi bạn tự tải file mới lên
  workflow_dispatch:        # nút chạy tay trong tab Actions

permissions:
  contents: write
  pages: write
  id-token: write

concurrency:
  group: pages
  cancel-in-progress: false

jobs:
  update-and-deploy:
    runs-on: ubuntu-latest
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    steps:
      - uses: actions/checkout@v4

      - name: Lấy bài mới từ YouTube
        run: python3 update_music.py

      - name: Lưu thay đổi vào kho
        run: |
          if [ -n "$(git status --porcelain index.html)" ]; then
            git config user.name "music-bot"
            git config user.email "music-bot@users.noreply.github.com"
            git add index.html
            git commit -m "Cập nhật bài hát mới từ YouTube"
            git push
          else
            echo "Không có gì thay đổi"
          fi

      - name: Chuẩn bị file đăng
        run: |
          mkdir _site
          cp index.html _site/

      - uses: actions/configure-pages@v5
      - uses: actions/upload-pages-artifact@v3
        with:
          path: _site
      - id: deployment
        uses: actions/deploy-pages@v4
