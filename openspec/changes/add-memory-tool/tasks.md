## 1. Service Layer

- [x] 1.1 Thêm hàm `save_idea(vault_path, title, body, tags)` vào `app/services/vault_service.py` — tạo slug dạng `<YYYYMMDD>-<slug>`, gọi `create_note` với category `resources` và sub-path `ideas/`
- [x] 1.2 Đảm bảo slug có prefix ngày tháng năm (`YYYYMMDD`) để tránh trùng và dễ sort theo thời gian
- [x] 1.3 Raise `ValueError` nếu `title` rỗng hoặc thiếu

## 2. MCP Tool

- [x] 2.1 Đăng ký tool `save_idea` vào `mcp_server/tools/notes.py` với input schema: `title` (required), `body` (optional), `tags` (optional array)
- [x] 2.2 Gọi `vault_service.save_idea` và trả về `TextContent` với path của note
- [x] 2.3 Bắt `ValueError` từ service và trả về lỗi có thông báo rõ ràng

## 3. Tests

- [x] 3.1 Viết test `test_save_idea_minimal` — chỉ truyền title, kiểm tra file tồn tại và front matter đúng
- [x] 3.2 Viết test `test_save_idea_full` — truyền đủ title + body + tags, kiểm tra nội dung file
- [x] 3.3 Viết test `test_save_idea_git_commit` — sau khi save, kiểm tra git log có commit mới
- [x] 3.4 Viết test `test_save_idea_empty_title` — truyền title rỗng, kiểm tra ValueError
- [x] 3.5 Viết test `test_save_idea_slug_format` — kiểm tra folder name có dạng `<YYYYMMDD>-<slug>`

## 4. Kiểm tra thủ công

- [x] 4.1 Chạy `pytest` toàn bộ — tất cả tests phải pass
- [x] 4.2 Gọi thử `save_idea` qua Flask API hoặc trực tiếp và xác nhận file + git log trong `vault/`
