# Thư mục assets

App đọc các tài nguyên thương hiệu của bạn ở đây.

## Ảnh chân dung (cho thumbnail YouTube và carousel)

App có thể ghép ảnh mặt của bạn vào thumbnail và slide cover của carousel.

- Đặt 1 file tên **`face-cutout.png`** ngay trong thư mục này.
- Yêu cầu: ảnh PNG **nền trong suốt** (đã tách nền), chân dung bạn hoặc người đại diện thương hiệu.
- Gợi ý: dùng công cụ tách nền bất kỳ (vd remove.bg) rồi xuất PNG.

Nếu **chưa có** file này, app vẫn tạo thumbnail và carousel bình thường, chỉ là **không có mặt**.

> Hãy chuẩn bị ảnh này TRƯỚC khi bấm tạo carousel/thumbnail nếu bạn muốn có mặt trong ảnh.

## Brand chữ trên ảnh

Tên thương hiệu và label hiển thị trên ảnh lấy từ `.env`:

```
BRAND_NAME=Your Brand
BRAND_LABEL=yourbrand.com
```
