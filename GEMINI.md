# GEMINI.md — Django + SQLite 教師課程登分系統（uv + Gemini CLI）
> 本檔案用於驅動 Gemini CLI 在專案中逐步產生、修改與驗證程式碼。請將此檔放在專案根目錄（與 `manage.py` 同層）。

---

## 0) 專案目標（必讀）
你要協助我用 **Django** 框架與 **SQLite** 完成一套「教師課程登分系統」，並符合以下需求：

### 角色
1. **管理者（Admin/Staff）**
   - 管理課程清單（新增/修改/刪除）
   - 新增教師帳號、管理使用者（含停用、重設密碼）
2. **教師（Teacher）**
   - 只管理「自己授課課程」
   - 管理該課程修課名單
   - 登錄修課學生：**平時、期中、期末**分數
   - 設定課程配分比例（平時/期中/期末加總為 100）
   - 系統依比例自動計算「學期總成績」
3. **學生（Student）**
   - 可自行註冊帳號
   - 可選課 / 退選
   - 可查看課程資訊與自己在課程中的分數

### 個人資料（教師/學生皆可）
- 修改姓名（顯示名稱）、密碼、個人圖片（頭像）

### 課程資訊至少包含
- 課程代碼、課程名稱、授課教師、修課學生清單（透過選課關聯）

---

## 1) 開發限制與規範（必遵守）
- 使用 **Django + SQLite**（不使用 PostgreSQL/MySQL）。
- 使用 **uv** 管理 Python 版本與套件，依賴需寫入 `pyproject.toml`。
- 以 **Django 內建 auth** 為基礎（可自訂 `AbstractUser`）。
- 不引入過多外部套件（除必要：Pillow）。
- UI 以 Django templates 為主（不做 React/Vue）。
- 權限控制必須明確：  
  - Admin 可管理全部  
  - Teacher 僅能存取自己的課程/學生/成績  
  - Student 僅能存取自己的資料/選課/成績
- 每個核心功能必須有最小可行的頁面（CRUD 或列表/表單頁）。
- 所有使用者輸入需做後端驗證（weights 加總、分數範圍、權限）。
- 媒體檔（頭像）需可於開發環境顯示（MEDIA_ROOT/MEDIA_URL）。

---

## 2) 套件安裝（uv）
請你在專案根目錄執行並確認以下依賴寫入 `pyproject.toml`：

### 2.1 Runtime dependencies
- `django`
- `pillow`

### 2.2 Dev dependencies（可選，但建議）
- `python-dotenv`
- `django-extensions`
- `django-debug-toolbar`

#### 指令（請按順序）
```bash
uv init
uv add django pillow
uv add --dev python-dotenv django-extensions django-debug-toolbar
```

---

## 3) 專案建立（Django）
請你依下列結構建立 Django 專案與 app：

### 3.1 建立專案與 apps
```bash
uv run django-admin startproject config .
uv run python manage.py startapp accounts
uv run python manage.py startapp courses
uv run python manage.py startapp grading
```

### 3.2 設定 config/settings.py
請完成並確認：
- `INSTALLED_APPS` 加入 `accounts`, `courses`, `grading`
- 啟用 templates（預設即可）
- 設定 `MEDIA_URL`、`MEDIA_ROOT`
- 設定 `AUTH_USER_MODEL = "accounts.User"`（若採自訂 User）
- SQLite 預設不改
- 開發期允許顯示 media（在 `config/urls.py` 加上 static）

---

## 4) 資料模型（Models）— 必須依此實作
### 4.1 accounts app
#### User（建議：繼承 AbstractUser）
欄位/需求：
- `role`: choices = `ADMIN`, `TEACHER`, `STUDENT`（預設 STUDENT）
- `display_name`: 可空，但建議必填（註冊時填）
- `avatar`: ImageField（可空）
- 其餘沿用 Django User（username/email/password 等）

#### 行為
- Student 註冊：建立 role=STUDENT
- Admin 建立 Teacher：role=TEACHER
- 教師/學生可在個人頁修改 display_name/avatar，密碼用 Django 內建改密碼流程

### 4.2 courses app
#### Course
- `code`（課程代碼，字串，建議 unique 或在同學期 unique）
- `name`（課程名稱）
- `teacher`（FK -> accounts.User，限制 role=TEACHER）
- `created_at`, `updated_at`

#### Enrollment（選課）
- `course`（FK）
- `student`（FK -> accounts.User，限制 role=STUDENT）
- `status`：`ENROLLED` / `DROPPED`（退選不刪資料）
- `created_at`, `updated_at`
- 約束：`UniqueConstraint(course, student)`（同一門課不重複選課）

### 4.3 grading app
#### GradePolicy（配分比例）
- `course`（OneToOne -> Course）
- `weight_usual`（平時 0~100）
- `weight_midterm`（期中 0~100）
- `weight_final`（期末 0~100）

驗證：
- 三者加總必須為 100（Model clean / Form clean / save 前檢核）

#### GradeRecord（成績）
- `enrollment`（OneToOne -> Enrollment）
- `usual_score`（0~100，可為 null）
- `midterm_score`（0~100，可為 null）
- `final_score`（0~100，可為 null）
- `total_score`（0~100，可為 null，建議每次 save 重新計算）

計算策略（請統一採用）：
- 若某項分數為 null，視為 0 分計算 total_score  
- total_score = usual*wu/100 + midterm*wm/100 + final*wf/100  
- 若尚未設定 GradePolicy，total_score 先設為 null 並在 UI 提示需先設定配分

---

## 5) 權限與視圖（Views/URLs/Templates）— 必須具備
請以 Django class-based views（或 function-based 亦可）實作下列最小功能頁：

### 5.1 登入/登出/註冊
- `/accounts/register/`：學生註冊（role=STUDENT）
- `/accounts/login/`、`/accounts/logout/`
- `/accounts/profile/`：查看/修改 display_name、avatar
- `/accounts/password/`：修改密碼（可用 Django auth views）

### 5.2 管理者功能（可透過 Django admin + 少量前台頁）
- 在 Django admin 可：
  - 管理 Course
  - 管理 User（建立 teacher）
  - 檢視 Enrollment、GradePolicy、GradeRecord（可選）

### 5.3 教師端
- `/teacher/courses/`：列出自己授課課程
- `/teacher/courses/<id>/students/`：修課名單
- `/teacher/courses/<id>/policy/`：設定配分（GradePolicy）
- `/teacher/courses/<id>/grades/`：登分（列表 + 編輯單一學生分數）
  - 編輯後自動更新 total_score

### 5.4 學生端
- `/student/courses/`：可選課程列表（顯示課程代碼/名稱/教師）
- `/student/courses/<id>/enroll/`：選課
- `/student/courses/<id>/drop/`：退選（status=DROPPED）
- `/student/my-courses/`：已選課列表
- `/student/my-grades/`：我的成績總覽（依課程）

---

## 6) 介面與 UX（最小可用即可）
- 使用 Django templates（可用簡單 base.html）
- 必須提供：
  - 課程列表表格
  - 表單（註冊、編輯個人資料、設定配分、登分）
  - 成績顯示頁（學生端）
- 不需漂亮，但必須可用且清楚

---

## 7) 你要如何分步產生程式碼（Gemini CLI 任務清單）
請依序完成，每完成一項就跑 migration / runserver 驗證：

### Task A — 專案骨架與設定
1. 建立 Django 專案與 apps
2. settings.py：INSTALLED_APPS、MEDIA、AUTH_USER_MODEL
3. urls.py：加入 accounts/courses/grading 路由與 media static

### Task B — Models + Admin
1. accounts.User
2. courses.Course, courses.Enrollment
3. grading.GradePolicy, grading.GradeRecord
4. 註冊到 Django admin（可管理）
5. `makemigrations` + `migrate`

### Task C — Authentication（註冊/登入/個人資料）
1. Student 註冊頁（含 display_name）
2. Login/Logout
3. Profile edit（含 avatar 上傳）
4. 密碼修改（可用 Django 內建）

### Task D — Teacher 功能
1. 教師課程列表
2. 課程學生名單（由 Enrollment）
3. 配分設定頁（GradePolicy 驗證總和 100）
4. 登分頁（GradeRecord CRUD，更新 total_score）

### Task E — Student 功能
1. 可選課程列表
2. 選課/退選（更新 Enrollment.status）
3. 我的課程/我的成績頁

### Task F — 權限檢核
- 教師不可存取他人課程
- 學生不可看他人成績
- 管理者可管理全部

---

## 8) 必跑指令（每個階段完成後）
```bash
uv run python manage.py makemigrations
uv run python manage.py migrate
uv run python manage.py createsuperuser
uv run python manage.py runserver
```

---

## 9) Gemini CLI 提示詞（可直接貼）
> 你可以在 Gemini CLI 互動模式逐段貼上，或以 `gemini -p` 單次呼叫。

### Prompt 1：建立 Models 與 Admin
請讀取 GEMINI.md 並依規格建立 accounts/courses/grading 三個 app 的 models、admin 註冊、migrations，確保可 migrate 成功。

### Prompt 2：建立註冊/登入/個人資料頁
請依 GEMINI.md 實作學生註冊、登入/登出、個人資料編輯（含頭像上傳與顯示），並提供最小 templates。

### Prompt 3：教師端（課程/配分/登分）
請依 GEMINI.md 實作教師端頁面：課程列表、課程學生名單、配分設定（總和=100 驗證）、登分頁（自動計算 total_score），並確保權限限制正確。

### Prompt 4：學生端（選課/退選/看成績）
請依 GEMINI.md 實作學生端頁面：課程列表、選課/退選、我的課程、我的成績（含 total_score），並確保權限限制正確。

### Prompt 5：權限與測試
請補強權限檢查（teacher/student/admin），並撰寫基本測試（可用 Django TestCase）驗證：選課唯一性、配分總和、教師不可跨課程、學生不可看他人成績。

---

## 10) 完成驗收（Definition of Done）
- `uv run python manage.py runserver` 可正常啟動
- Student 可註冊、登入、選課/退選、查看成績
- Teacher 可登入、設定配分、登分、查看修課名單
- Admin 可在後台管理課程與教師帳號
- 頭像上傳與顯示正常
- 權限錯誤會回 403 或導回登入頁（不可越權成功）

---
