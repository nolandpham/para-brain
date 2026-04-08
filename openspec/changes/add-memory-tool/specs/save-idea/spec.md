## ADDED Requirements

### Requirement: Lưu ý tưởng qua MCP tool
AI assistant SHALL có thể gọi tool `save_idea` để lưu một ý tưởng vào vault với tối thiểu chỉ cần `title`. Tool MUST tạo file Markdown tại `vault/resources/ideas/<YYYYMMDD>-<slug>/note.md` với YAML front matter đầy đủ và tự động commit Git.

#### Scenario: Lưu ý tưởng chỉ với title
- **WHEN** MCP client gọi `save_idea` với `{"title": "Học Rust"}`
- **THEN** hệ thống tạo file tại `resources/ideas/<YYYYMMDD>-hoc-rust/note.md`
- **THEN** file chứa front matter với `title`, `tags: []`, `created: <today>`
- **THEN** tool trả về `{"path": "resources/ideas/<YYYYMMDD>-hoc-rust/note.md"}`

#### Scenario: Lưu ý tưởng với đầy đủ thông tin
- **WHEN** MCP client gọi `save_idea` với `{"title": "Học Rust", "body": "Bắt đầu từ The Book", "tags": ["learning", "rust"]}`
- **THEN** hệ thống tạo file với body và tags đúng như đã truyền vào

#### Scenario: Commit Git tự động
- **WHEN** `save_idea` tạo note thành công
- **THEN** vault Git repository MUST có commit mới với message `idea: <YYYYMMDD>-<slug>`

#### Scenario: Slug trùng nhau không gây lỗi
- **WHEN** hai ý tưởng có cùng title được lưu vào cùng một ngày
- **THEN** hệ thống MUST không báo lỗi — note thứ hai ghi đè lên note thứ nhất

### Requirement: Input validation cho save_idea
Tool `save_idea` MUST trả về lỗi rõ ràng nếu input không hợp lệ.

#### Scenario: Thiếu title
- **WHEN** MCP client gọi `save_idea` không có field `title`
- **THEN** tool MUST trả về lỗi với message mô tả field bị thiếu

#### Scenario: Title rỗng
- **WHEN** MCP client gọi `save_idea` với `{"title": ""}`
- **THEN** tool MUST trả về lỗi `title không được để trống`
