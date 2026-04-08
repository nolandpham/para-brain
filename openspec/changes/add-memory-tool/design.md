## Context

Para-brain hiện có `create_note` trong `vault_service` và cơ sở hạ tầng Git commit sẵn. MCP server đã đăng ký tool `create_note` và `list_notes`. Tuy nhiên chưa có cách nhanh để AI assistant lưu một ý tưởng tức thì — người dùng phải tự chỉ định category, slug, front matter. Tool `save_idea` bọc logic đó lại thành một thao tác duy nhất, không yêu cầu AI biết về cấu trúc PARA.

## Goals / Non-Goals

**Goals:**
- Thêm MCP tool `save_idea` cho phép lưu ý tưởng chỉ với `title` + `body` (optional) + `tags` (optional)
- Ý tưởng lưu vào `vault/resources/ideas/<slug>/note.md`
- Tự động commit Git sau khi lưu
- Tool trả về path của note vừa tạo

**Non-Goals:**
- Không thêm category PARA mới
- Không hỗ trợ update/delete ý tưởng (scope riêng)
- Không có search/recall trong task này
- Không có UI trên Flask dashboard (scope riêng)

## Decisions

### 1. Lưu ideas dưới `resources/ideas/` thay vì category riêng
**Quyết định:** Dùng `vault/resources/ideas/<slug>/note.md`
**Lý do:** PARA không có category "ideas" — ideas gần nhất với `resources` (tư liệu tham khảo, không có deadline). Thêm category mới sẽ phá vỡ quy ước PARA.
**Thay thế đã cân nhắc:** Tạo `vault/ideas/` ở root — bị loại vì đi ngược PARA method.

### 2. Tái sử dụng `vault_service.create_note` thay vì viết hàm mới
**Quyết định:** Gọi `create_note(category="resources", title=title, ...)` rồi tổ chức slug thành `ideas/<slug>`.
**Lý do:** Tránh trùng lặp logic tạo front matter và Git commit. Nếu cần, mở rộng `create_note` để hỗ trợ sub-folder.
**Thay thế đã cân nhắc:** Viết `save_idea` riêng trong `vault_service` — sẽ làm nếu logic phân kỳ đáng kể trong tương lai.

### 3. Đăng ký tool trong `mcp_server/tools/notes.py`
**Quyết định:** Thêm `save_idea` vào module `notes.py` hiện có thay vì tạo `memory.py` mới.
**Lý do:** Scope nhỏ, chỉ một tool — chưa đủ để tách module. Có thể tách sau khi có thêm memory tools.

## Risks / Trade-offs

- **[Risk] Slug trùng nhau nếu title giống nhau** → `create_note` đã dùng `exist_ok=True`, note sau sẽ ghi đè. Mitigation: thêm timestamp vào slug (e.g., `my-idea-20260408`).
- **[Risk] `ideas/` sub-folder làm `list_notes` trả về category sai** → `list_notes` đọc `parts[0]` là `resources`, đúng. Không ảnh hưởng.
