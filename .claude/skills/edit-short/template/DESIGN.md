# DESIGN — Light luxe, video dọc 1080×1920

Đổi palette ở đây và trong CSS đầu `scripts/build.py` nếu dùng brand khác. Giữ tỉ lệ và luật chuyển động.

## Palette
- Ivory `#FAF6EF` nền. Ivory deep `#F3ECE0` vùng lõm và màn wipe. Paper `#FFFFFF` thẻ.
- Ink `#17130D` chữ chính. Ink soft `#4A4339` chữ phụ. Ink muted `#8A8073` chữ phụ đề chưa nói. Line `rgba(23,19,13,.09)`.
- Plum `#4A3AE0` là điểm nhấn duy nhất: chữ nhấn, số đếm, chữ đang nói, pill chính.
- Lavender `#B7A8FF`, peach `#FFB39C`, sky `#9AD0FF`, sage `#A9E0C2`: mặt tile, icon, tint. Không dùng làm màu chữ.
- Tỉ lệ khoảng 70% ivory/paper, 20% ink, 10% pastel + plum.

## Chữ
Bricolage Grotesque 800 cho tiêu đề và số (`assets/fonts/display.ttf`). Be Vietnam Pro 600 cho nhãn và phụ đề (`assets/fonts/body.ttf`). Tiêu đề 84–96 px, số đếm 150 px tabular-nums, nhãn 28 px, phụ đề 46 px.

## Bố cục
- Tiêu đề: x 74..944, y 154..440.
- `split` 50/50: đồ họa y 470..1110, nhãn 2D y 1140, khung người nói y 1200..1758.
- `full` / `close`: khung người nói bo góc y 600..1540, không đồ họa.
- Phụ đề pill y 1596, rộng tối đa 900, tối đa 2 dòng.
- Khoảng cách tối thiểu: 28 px giữa đồ họa 3D và nhãn, 24 px giữa tiêu đề và đồ họa.

## Chuyển động
- Một timeline GSAP paused, đăng ký `window.__timelines[<id>]`.
- Vào cảnh bằng `fromTo`. Không exit trước wipe. Wipe ivory deep ngang là chuyển cảnh chính.
- Lật 3D chỉ dùng trong cảnh quy trình. Quạt thiết bị có float nhẹ với số lần lặp hữu hạn.
- Ease power3.out / expo.out. back.out chỉ cho icon, overshoot ≤ 1.4.
- Không `repeat:-1`, không `Math.random`, không `tl.call`, không onUpdate để đổi chữ (số đếm dùng chuỗi giá trị bật tắt theo khung).

## Không làm
Không nền tối, không neon, không pastel làm chữ, không viền dày màu, không thanh tiến độ hay nút điều khiển trong khung, không animate width/height, không đặt nhãn chữ bên trong phần tử xoay 3D.
