## Why

Các AI assistant sử dụng para-brain không có cách nào lưu lại những ý tưởng bất chợt nảy sinh trong lúc hội thoại. Nếu không có tool chuyên dụng, các ý tưởng đó sẽ mất đi khi session kết thúc. Tool này cho phép bất kỳ MCP client nào lưu ngay một ý tưởng vào vault mà không cần thao tác thủ công.

## What Changes

- Thêm MCP tool `save_idea` nhận vào tiêu đề, nội dung, và tags tùy chọn, rồi ghi thành file Markdown dưới `vault/resources/ideas/`
- Ý tưởng được commit Git tự động thông qua `git_service` hiện có
- Không thêm PARA category mới — ideas nằm trong `resources/` dưới dạng sub-folder

## Capabilities

### New Capabilities
- `save-idea`: MCP tool tạo một Markdown note có timestamp trong `vault/resources/ideas/`, kèm YAML front matter (title, tags, created). Trả về đường dẫn của note vừa lưu.

### Modified Capabilities
(không có)

## Impact

- `mcp_server/tools/notes.py` — bổ sung đăng ký tool `save_idea`
- `app/services/vault_service.py` — tái sử dụng `create_note` với category `resources` và slug prefix `ideas/`
- Không thêm dependency mới
- Không có breaking change với các tool hiện có
