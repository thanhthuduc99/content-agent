# Skill edit video YouTube

| Skill | Dùng cho |
|---|---|
| `youtube` | Video dài, trọn quy trình: cắt vấp, B-roll, thumbnail, title/description, up YouTube (private) |
| `edit-long` | Video dài 10-40 phút: quay màn hình + webcam hoặc talking head |
| `edit-long-2` | Video dài chỉ có mặt người nói, nhịp nhanh, màu Contentta |
| `edit-short` | Video ngắn dọc 1080x1920, phụ đề karaoke, motion graphics |

## Cài

`youtube` và `edit-long` gọi file theo đường dẫn `~/.claude/skills/`, nên cần chép vào thư mục đó.
Lệnh dưới bỏ qua skill đã có trên máy, không ghi đè.

Windows (PowerShell, chạy ở thư mục gốc repo):

```powershell
$dst = "$HOME\.claude\skills"
New-Item -ItemType Directory -Force $dst | Out-Null
Get-ChildItem .claude\skills -Directory | Where-Object { -not (Test-Path "$dst\$($_.Name)") } | Copy-Item -Destination $dst -Recurse
```

macOS / Linux:

```bash
mkdir -p ~/.claude/skills
for d in .claude/skills/*/; do n=$(basename "$d"); [ -e ~/.claude/skills/"$n" ] || cp -r "$d" ~/.claude/skills/"$n"; done
```

Yêu cầu máy và cách dùng chi tiết: xem README của 2 repo nguồn.

## Nguồn (MIT)

- `youtube`, `edit-long`, `edit-long-2`: https://github.com/thanhthuduc99/youtube-ai-editor (commit 4d58607, 30/10/2026)
- `edit-short`: https://github.com/thanhthuduc99/edit-short-skill (commit f8185d8, 15/09/2026)
