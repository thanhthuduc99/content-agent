# Content Agent

App quản lý sản xuất và đăng nội dung đa nền tảng. Bạn tạo content (tự viết hoặc nhờ AI), tạo ảnh thumbnail/carousel, lên lịch, đăng 1 lần ra nhiều nền tảng qua Blotato, và quản lý comment/DM qua Zernio. Tất cả thao tác trong web app, không cần lệnh dòng.

![Trang Tổng hợp của app với 3 bài demo: video YouTube, post và video ngắn](docs/images/content-overview.png)

*Trang Tổng hợp: mọi content ở một chỗ, lọc theo loại, trạng thái và nền tảng.*

## Tính năng

- Tạo content: viết tay hoặc để AI viết (dùng Claude Code subscription, không tốn phí API).
- 3 loại item: video YouTube dài, video ngắn, bài post.
- Tạo ảnh: thumbnail YouTube, ảnh đơn lead magnet, bộ carousel nhiều slide. Render bằng Satori, có thể ghép ảnh mặt của bạn.
- Đăng đa nền tảng qua Blotato: Facebook, Instagram, TikTok, LinkedIn, YouTube, Threads.
- Lên lịch, calendar, bảng kanban theo trạng thái.
- Inbox qua Zernio: theo dõi comment, trả lời, ẩn, like, gửi DM riêng, tự động hóa comment to DM.
- Analytics, trong đó YouTube analytics là tùy chọn.
- Research: dán link YouTube/GitHub/bài viết để tóm tắt và thu thập nguồn.

![Form tạo nội dung mới với chế độ AI viết hoặc tự dán](docs/images/create-content.png)

*Tạo nội dung: chọn loại, kiểu và chủ đề, rồi để AI viết hoặc tự dán.*

![Lịch đăng theo tháng, cột bên phải là các bài chưa lên lịch](docs/images/publishing-calendar.png)

*Lịch đăng: kéo bài từ cột "Chưa lên lịch" thả vào ngày muốn đăng.*

## Cấu trúc

```
content-agent/
├── web/        Next.js app (giao diện chính, chạy port 8502)
├── content/    Nội dung của bạn dạng markdown (source of truth)
├── _system/    Voice profile, business context, template cho AI (bạn tự chỉnh)
└── .env        API key (tự tạo từ .env.example, KHONG commit)
```

App đọc content từ thư mục `content/`, đọc key từ `.env` ở thư mục gốc. Chạy app từ thư mục `web/`.

## Yêu cầu trước khi cài

- Node.js 20 trở lên.
- Claude Code CLI đã đăng nhập trên máy chạy app. Tính năng AI viết content và sinh spec carousel gọi `claude` ở chế độ headless. Không đăng nhập thì phần AI không chạy, nhưng bạn vẫn dùng được chế độ viết tay.
- Tài khoản Blotato (để đăng bài).
- Tài khoản Zernio (để dùng inbox, comment, DM, analytics social).
- YouTube Data API là tùy chọn, chỉ cần nếu muốn xem analytics YouTube.

## Cài đặt và chạy

```bash
git clone https://github.com/thanhthuduc99/content-agent.git
cd content-agent
cp .env.example .env        # rồi mở .env điền key

cd web
npm install
npm run build
npm run start               # chạy tại http://localhost:8502
```

Khi sửa nội dung, có thể nhập key qua trang Settings trong app thay vì sửa `.env`.

## Lấy và cài Zernio API key

1. Đăng nhập zernio.com.
2. Vào phần API hoặc Settings để tạo API key mới.
3. Copy key.
4. Dán key theo 1 trong 2 cách:
   - Mở trang Settings trong app rồi dán vào ô Zernio key, hoặc
   - Mở file `.env` ở thư mục gốc, dán vào dòng `ZERNIO_API_KEY=`.
5. Vào trang Accounts trong app để kiểm tra các tài khoản social đã kết nối hiện ra.

Để dùng comment to DM, vào zernio.com tạo webhook trỏ tới `https://<domain-cua-ban>/api/inbox/webhook`, chọn event `comment.received`.

![Trang Settings với trạng thái Blotato, Zernio và ô dán Zernio API key](docs/images/settings-zernio-key.png)

*Trang Settings: dán Zernio key và xem tích hợp nào đã cấu hình. App không hiện lại key.*

## Blotato: đăng bài đa nền tảng

App chủ yếu dùng Blotato để đăng vì 1 API đăng được ra nhiều nền tảng cùng lúc: Facebook, Instagram, TikTok, LinkedIn, YouTube, Threads.

Cách cấu hình:

1. Tạo tài khoản Blotato, connect các tài khoản social của bạn vào Blotato.
2. Lấy `BLOTATO_API_KEY` trong tài khoản, dán vào `.env`.
3. Mỗi nền tảng có 1 account ID riêng trong Blotato. Dán vào các biến `BLOTATO_*_ACCOUNT_ID` trong `.env`. Chỉ cần điền nền tảng nào bạn muốn đăng.

### Đăng đa page (nhiều trang/nhiều thương hiệu)

- Nếu chỉ có 1 tài khoản Blotato, bạn vẫn đăng được nhiều nền tảng, và có thể thêm 1 Instagram thứ 2 qua `BLOTATO_INSTAGRAM2_ACCOUNT_ID`.
- Nếu muốn đăng cho nhiều page hoặc nhiều thương hiệu khác nhau, nên dùng 2 key Blotato (2 tài khoản Blotato), mỗi key gắn 1 nhóm page. Đổi key trong `.env` theo thương hiệu bạn đang chạy.

## YouTube Analytics (tùy chọn)

Chỉ cần nếu bạn muốn xem tab analytics YouTube. Các tính năng khác chạy bình thường khi bỏ qua phần này.

1. Vào Google Cloud Console, tạo 1 project.
2. Bật YouTube Data API v3.
3. Tạo OAuth client dạng Desktop, lấy Client ID và Client Secret.
4. Chạy luồng OAuth để lấy refresh token (script `web/scripts/yt-oauth.mjs` hỗ trợ việc này).
5. Điền vào `.env`: `YOUTUBE_API_KEY`, `YOUTUBE_OAUTH_CLIENT_ID`, `YOUTUBE_OAUTH_CLIENT_SECRET`, `YOUTUBE_OAUTH_REFRESH_TOKEN`.

## Ảnh mặt cho thumbnail và carousel

App có thể ghép ảnh chân dung của bạn vào thumbnail YouTube và slide cover của carousel.

- Chuẩn bị 1 ảnh PNG nền trong suốt (đã tách nền), đặt tên `face-cutout.png`.
- Bỏ vào thư mục `content/_assets/`.
- Hãy chuẩn bị ảnh này TRƯỚC khi bấm tạo carousel/thumbnail nếu bạn muốn có mặt trong ảnh.
- Nếu chưa có ảnh, app vẫn tạo ảnh bình thường, chỉ là không có mặt.

Tên thương hiệu hiện trên ảnh lấy từ `.env`: `BRAND_NAME` và `BRAND_LABEL`.

## Deploy lên domain qua Cloudflare Tunnel

Cách đưa app từ localhost lên 1 domain công khai mà không cần mở port hay VPS.

1. Cài `cloudflared` trên máy chạy app (tải từ trang Cloudflare).
2. Đăng nhập Cloudflare:
   ```bash
   cloudflared tunnel login
   ```
3. Tạo tunnel (đặt tên tùy ý, ví dụ `content-agent`):
   ```bash
   cloudflared tunnel create content-agent
   ```
4. Trỏ domain của bạn vào tunnel (domain phải nằm trong Cloudflare của bạn):
   ```bash
   cloudflared tunnel route dns content-agent app.your-domain.com
   ```
5. Tạo file config `~/.cloudflared/config.yml`:
   ```yaml
   tunnel: content-agent
   credentials-file: C:\Users\<ban>\.cloudflared\<tunnel-id>.json
   ingress:
     - hostname: app.your-domain.com
       service: http://localhost:8502
     - service: http_status:404
   ```
6. Chạy app rồi chạy tunnel:
   ```bash
   # cửa sổ 1: trong thư mục web/
   npm run start
   # cửa sổ 2:
   cloudflared tunnel run content-agent
   ```
   Trên Windows có thể dùng sẵn `web/start-public.bat` (nhớ đổi tên tunnel cho khớp).
7. Mở `https://app.your-domain.com` để kiểm tra.

### Cảnh báo bảo mật

App không có lớp đăng nhập. Ai có URL đều đăng bài và xem inbox được. Khi public qua tunnel, hãy bật Cloudflare Access (Zero Trust) để chặn theo email, hoặc giới hạn truy cập bằng cách khác.

## Bảo mật key

- Toàn bộ key nằm trong `.env` và `web/data/app-keys.json`, cả hai đã được `.gitignore` chặn.
- Không commit key lên git. Nếu lỡ commit, hãy rotate key ngay.
