# assets/

Repo không kèm media. Các file sẽ có sau khi chạy script:

| File | Tạo bởi | Ghi chú |
|---|---|---|
| `source.mp4` | `scripts/prepare.py "<video gốc>"` | H.264 30 fps. Nguồn HEVC/MOV không chạy trong Chrome nên luôn qua bước này. |
| `speech.wav`, `audio-final.wav` | `scripts/prepare.py` | Giọng 16 kHz để transcribe, giọng chuẩn hóa −16 LUFS để mix. |
| `transcript.json` | `scripts/transcribe.py` | faster-whisper, mốc thời gian từng chữ. |
| `fonts/display.ttf`, `fonts/body.ttf`, `gsap.min.js` | `scripts/setup_assets.py` | Bricolage Grotesque 800, Be Vietnam Pro 600 (SIL OFL), GSAP 3.14.2. |
| `broll-<name>.mp4` | `scripts/capture_broll.py` | Quay trang web public theo `project.json`. |
| `<tên>.mp4` bạn tự quay | Bạn | Ví dụ `fb-screen.mp4`. Re-encode H.264 `-g 30` trước khi dùng. |
| `sfx/*.mp3` | `scripts/sound_mix.py` hoặc bạn | Tự copy từ thư viện media-use nếu có. Thiếu file nào thì cue đó bị bỏ qua. |
| `mix-final.wav` | `scripts/sound_mix.py` | Giọng + SFX, đúng thời lượng nguồn. |
