# Caro AI

Dự án xây dựng trò chơi Caro giữa người chơi và máy tính bằng Python.

## 1. Thông tin dự án

- **Ngôn ngữ:** Python
- **Giao diện:** Pygame
- **Số thành viên:** 4
- **Luật chơi:** >=5 quân liên tiếp để chiến thắng.
- **Đối thủ:** AI sử dụng thuật toán tìm kiếm và đánh giá thế cờ.

## 2. Cấu trúc thư mục

```text
caro-ai/
│
├── main.py
├── requirements.txt
├── README.md
│
├── game/                  # Logic trò chơi
│   ├── __init__.py
│   ├── ...
│
├── ai/                    # Thuật toán AI
│   ├── __init__.py
│   ├── Public.py
|   ├── Algorithm.py
│
├── ui/                    # Giao diện
│   ├── __init__.py
│   ├── app.py
│   ├── ...
│
├── controller/            # Điều khiển và tích hợp
│   ├── __init__.py
│   └── game_controller.py
│
│── tests/                 # Kiểm thử
│   └── ...
```

## 3. Phân công công việc

| Thành viên | Phụ trách            | Thư mục                  |
| ---------- | -------------------- | ------------------------ |
| Hoàng Hiệp | Bàn cờ, luật chơi    | `game/`                  |
| Khánh Duy  | Thuật toán AI        | `ai/`                    |
| Minh Quang | Giao diện            | `ui/`                    |
| Minh Luân  | Controller, tích hợp | `controller/`, `main.py` |

## 4. Quy ước chung

### Biểu diễn bàn cờ

Sử dụng ma trận hai chiều:

- `-`: Ô trống.
- `1`: Người chơi.
- `2`: AI.

Quy ước tọa độ: `(row, col)`.

### Giao tiếp giữa các module

- AI nhận bàn cờ và trả về tọa độ nước đi `(row, col)`.
- AI không trực tiếp cập nhật bàn cờ.
- Game Logic chịu trách nhiệm thực hiện và kiểm tra nước đi.
- UI chỉ xử lý hiển thị và thao tác người dùng.
- Controller chịu trách nhiệm điều phối các module.

Các hàm giao tiếp cụ thể sẽ được thống nhất trước khi triển khai.

## 5. Cài đặt và chạy chương trình

Cài đặt thư viện:

```bash
pip install -r requirements.txt
```

Chạy chương trình:

```bash
python main.py
```

Chạy kiểm thử controller và AI:

```bash
python -m unittest discover -s tests -v
```

## 6. Quy tắc với Git

### 6.1. Quy tắc commit

- Mỗi thành viên phát triển phần việc trên branch riêng.
- 2 branch chính: `main` và `dev`.
- Đặt tên branch theo dạng `feature/tên-thành-viên/tên-module`. VD: `feature/duy/ai`, `feature/hiep/ui`, `feature/quang/game`, `feature/luan/controller`.
- Không tự ý thay đổi cấu trúc dữ liệu hoặc giao diện hàm đã thống nhất.
- Kiểm tra code trước khi tạo Pull Request.
- Chỉ người phụ trách **Controller** mới được merge code vào `dev` và `main`.

### 6.2. Hướng dẫn sử dụng Git

#### 1. Sau khi clone repo, tạo branch mới từ `dev`:

```bash
git clone https://github.com/ht-khtn/nmcntt_caro-ai.git

cd nmcntt_caro-ai

# Lấy thông tin branch mới nhất
git fetch origin

# Tạo local branch dev theo origin/dev
git switch --track -c dev origin/dev

# Tạo branch cá nhân từ dev
git switch -c feature/tên-thành-viên/tên-module
```

#### 2. Lần đầu commit:

Dùng `git status` để kiểm tra branch hiện tại và file thay đổi:

```bash
git status # CỰC QUAN TRỌNG, kiểm tra branch hiện tại và file thay đổi
```

Nếu sai branch:

```bash
git switch feature/tên-thành-viên/tên-module
```

Sau đó mới chạy:

```bash
git add .
git commit -m "(tên-module): initial commit"
git push -u origin feature/tên-thành-viên/tên-module

```

#### 3. Những lần commit tiếp theo:

Dùng `git status` để kiểm tra branch hiện tại và file thay đổi:

```bash
git status # CỰC QUAN TRỌNG, kiểm tra branch hiện tại và file thay đổi
```

Nếu sai branch:

```bash
git switch feature/tên-thành-viên/tên-module
```

Sau đó mới chạy:

```bash
git add .
git commit -m "message" # Xem phần 6.3 để biết cách đặt message
git push
```

#### 4. Lấy code mới từ dev

Dùng `git status` để kiểm tra branch hiện tại và file thay đổi:

```bash
git status # CỰC QUAN TRỌNG, kiểm tra branch hiện tại và file thay đổi
```

Nếu sai branch:

```bash
git switch feature/tên-thành-viên/tên-module
```

Lấy những thay đổi mới nhất từ `dev` về branch cá nhân:

```bash
git fetch origin
git merge origin/dev
git push
```

Lưu ý:

- Phải đang ở branch cá nhân khi thực hiện merge.
- Đảm bảo đã commit và push các thay đổi đang làm.
- Nếu xảy ra conflict, phải giải quyết hoàn toàn trước khi tiếp tục.

#### 5. Tạo Pull Request (Lấy thay đổi của mình đem lên dev)

**Bước 1**: Commit và push lên branch cá nhân (mục 3)
**Bước 2**: Vào GitHub, chọn tab Pull Request -> New Pull Request.
**Bước 3**: Chọn base là `dev`, compare là branch cá nhân, nhấn Create Pull Request.

### 6.3. Quy tắc đặt tên commit

#### Đối với commit trên các branch:

Cấu trúc: `(tên-thành-viên/tên-module): nội-dung. File đã sửa: danh-sách-file-đã-sửa`.
VD:

- `(duy/ai): Thực hiện thuật toán minimax. File đã sửa: ai/minimax.py`,
- `(quang/ui): Thêm giao diện bàn cờ. File đã sửa: ui/app.py`,
- `(hiep/game): Cập nhật quy tắc cho điều kiện thắng. File đã sửa: game/rules.py`.

#### Đối với commit đối với README.md, requirements.txt:

Thay đổi README: `(tên thành viên/docs): nội-dung. File đã sửa: danh-sách-file-đã-sửa`.
Thay đổi requirements: `(tên thành viên/config): nội-dung. File đã sửa: danh-sách-file-đã-sửa`.
VD:

- `(duy/docs): Cập nhật README. File đã sửa: README.md`,
- `(hiep/config): Cập nhật requirements. File đã sửa: requirements.txt`

## 7. Công nghệ và thuật toán dự kiến

- Python: Ngôn ngữ lập trình.
- Pygame: Xây dựng giao diện.
- Minimax: Thuật toán tìm kiếm nước đi.
- Alpha-Beta Pruning: Tối ưu quá trình tìm kiếm.
- Heuristic Evaluation: Đánh giá trạng thái bàn cờ.

Các công nghệ và thuật toán có thể được điều chỉnh trong quá trình phát triển.

## 8. Đặc tả chi tiết

### 8.1. Game Logic

#### 8.1.1. Sơ đồ module

Các thành phần sau được export từ `game/__init__.py` và có thể import trực tiếp từ package `game`.

**`game/board.py`**:

```python
is_full(grid, empty_symbol=EMPTY)

class Board:
    __init__(size=DEFAULT_BOARD_SIZE)
    is_within_bounds(row, col)
    is_valid_move(row, col)
    place_move(row, col, player)
    undo_move()
    get_last_move()
    is_full()
    get_board()
    reset()
```

**`game/rules.py`**:

```python
check_win(board, row, col, player, win_length=DEFAULT_WIN_LENGTH)
has_won(board, player, win_length=DEFAULT_WIN_LENGTH)
get_consecutive_cells(board, row, col, player, dr, dc)
get_winning_cells(board, row, col, player, win_length=DEFAULT_WIN_LENGTH)
```

Các hằng số được export:

- `EMPTY`: Ký hiệu ô trống (`"-"`).
- `PLAYER_HUMAN`: Giá trị quân người chơi (`1`).
- `PLAYER_AI`: Giá trị quân AI (`2`).
- `DEFAULT_BOARD_SIZE`: Kích thước bàn cờ mặc định (`15`).
- `DEFAULT_WIN_LENGTH`: Số quân mặc định để thắng (`5`).

#### 8.1.2. Đặc tả function

**`game/board.py / Board.__init__(size=DEFAULT_BOARD_SIZE)`**:

- Tham số: `size` – Kiểu int, kích thước bàn cờ vuông.
- Trả về: Đối tượng `Board`.
- Chức năng: Khởi tạo bàn cờ trống và lịch sử nước đi. `size` phải lớn hơn `0`; nếu không sẽ phát sinh `ValueError`.

**`game/board.py / Board.is_within_bounds(row, col)`**:

- Tham số: `row`, `col` – Chỉ số hàng và cột, bắt đầu từ `0`.
- Trả về: `bool` – `True` nếu tọa độ nằm trong bàn cờ.

**`game/board.py / Board.is_valid_move(row, col)`**:

- Tham số: `row`, `col` – Tọa độ nước đi.
- Trả về: `bool` – `True` nếu tọa độ nằm trong bàn cờ và ô đó đang trống.

**`game/board.py / Board.place_move(row, col, player)`**:

- Tham số:
  - `row`, `col`: Tọa độ cần đánh.
  - `player`: Giá trị quân cờ, thường là `PLAYER_HUMAN` hoặc `PLAYER_AI`.
- Trả về: `bool` – `True` nếu đặt quân thành công; `False` nếu tọa độ không hợp lệ hoặc ô đã có quân.
- Chức năng: Cập nhật bàn cờ và thêm nước đi vào lịch sử.

**`game/board.py / Board.undo_move()`**:

- Tham số: Không có.
- Trả về: Tuple `(row, col, player)` của nước đi vừa hoàn tác, hoặc `None` nếu chưa có nước đi.
- Chức năng: Gỡ nước đi gần nhất khỏi bàn cờ và lịch sử.

**`game/board.py / Board.get_last_move()`**:

- Tham số: Không có.
- Trả về: Tuple `(row, col, player)` của nước đi gần nhất, hoặc `None` nếu lịch sử trống.

**`game/board.py / Board.is_full()`**:

- Tham số: Không có.
- Trả về: `bool` – `True` nếu bàn cờ không còn ô trống.

**`game/board.py / is_full(grid, empty_symbol=EMPTY)`**:

- Tham số: Ma trận bàn cờ và ký hiệu ô trống.
- Trả về: `bool` – `True` nếu bàn cờ không còn ô trống. `Board.is_full()` dùng chung hàm này.

**`game/board.py / Board.get_board()`**:

- Tham số: Không có.
- Trả về: Bản sao ma trận bàn cờ (`list[list[str | int]]`); có thể cập nhật bản sao mà không làm thay đổi bàn cờ gốc.

**`game/board.py / Board.reset()`**:

- Tham số: Không có.
- Trả về: Không có.
- Chức năng: Xóa bàn cờ và lịch sử nước đi.

**`game/rules.py / check_win(board, row, col, player, win_length=DEFAULT_WIN_LENGTH)`**:

- Tham số:
  - `board`: Ma trận bàn cờ.
  - `row`, `col`: Tọa độ nước đi vừa đánh.
  - `player`: Giá trị quân cờ cần kiểm tra.
  - `win_length`: Số quân liên tiếp cần để thắng.
- Trả về: `bool` – `True` nếu nước đi tại tọa độ đã tạo thành ít nhất `win_length` quân liên tiếp theo hàng ngang, dọc hoặc chéo.

**`game/rules.py / has_won(board, player, win_length=DEFAULT_WIN_LENGTH)`**:

- Tham số:
  - `board`: Ma trận bàn cờ.
  - `player`: Giá trị quân cờ cần kiểm tra.
  - `win_length`: Số quân liên tiếp cần để thắng.
- Trả về: `bool` – `True` nếu `player` có chuỗi thắng ở bất kỳ vị trí nào trên bàn.

**`game/rules.py / get_consecutive_cells(board, row, col, player, dr, dc)`**:

- Trả về: Danh sách tọa độ liên tiếp cùng quân cờ theo một hướng, bắt đầu tại `(row, col)`. AI dùng chung phép dò chuỗi này khi đánh giá thế cờ.

**`game/rules.py / get_winning_cells(board, row, col, player, win_length=DEFAULT_WIN_LENGTH)`**:

- Tham số: Giống `check_win`.
- Trả về: Danh sách tọa độ `(row, col)` thuộc chuỗi quân thắng nếu đạt ít nhất `win_length`; trả về danh sách rỗng nếu không thắng hoặc tọa độ không hợp lệ.

### 8.2. AI

#### 8.2.1. Sơ đồ module

**`ai/Public.py`**:

```python
class Minimax:
    __init__(Computer, Player, win_length)
    choose_move(board)
```

**`ai/Algorithm.py`**:

```python
class Count:
    count_line(board, row, column, symbol, dr, dc)
    count_both_directions(board, row, column, symbol, dr, dc)
    count_open_and_end(board, row, column, symbol, dr, dc)

class Evaluate:
    __init__(Computer, Player, win_length)
    evaluate_board(board)
    evaluate_heuristic(board)
    evaluate_position(board, symbol)
```

AI dùng luật thắng và kiểm tra bàn đầy từ `game`; module AI chỉ chịu trách nhiệm tìm kiếm và chấm điểm.

#### 8.2.2. Đặc tả function

**`ai/Public.py / Minimax.__init__(Computer, Player, win_length)`**:

- Tham số:
  - `Computer`: Kiểu int – Giá trị đại diện cho quân AI trên bàn cờ.
  - `Player`: Kiểu int – Giá trị đại diện cho quân người chơi trên bàn cờ.
  - `win_length`: Kiểu int – Số quân liên tiếp cần đạt để chiến thắng.
- Chức năng:
  - Khởi tạo AI cùng các đối tượng đánh giá bàn cờ cần thiết.

**`ai/Public.py / Minimax.choose_move(board)`**:

- Tham số:
  - `board`: Kiểu `list[list[int | str]]` – Ma trận bàn cờ; ô trống là `"-"`, quân người chơi và AI lần lượt dùng giá trị `Player` và `Computer`.
- Trả về: Tuple `(row, col)` gồm tọa độ nước đi, hoặc `None` nếu không còn ô trống.
- Chức năng:
  - Chọn nước đi của AI dựa trên trạng thái bàn cờ hiện tại mà không tự cập nhật bàn cờ.

**`ai/Algorithm.py / Evaluate.__init__(Computer, Player, win_length)`**:

- Tham số: `Computer`, `Player` là giá trị quân cờ; `win_length` là số quân liên tiếp cần để thắng.
- Chức năng: Khởi tạo bộ đánh giá trạng thái bàn cờ, được `Minimax` sử dụng.

**`ai/Algorithm.py / Evaluate.evaluate_board(board)`**:

- Tham số: `board` – Ma trận bàn cờ.
- Trả về: Điểm kết thúc (`1000000` nếu AI thắng, `-1000000` nếu người chơi thắng, `0` nếu bàn cờ hòa), hoặc `None` nếu ván chưa kết thúc.

**`ai/Algorithm.py / Evaluate.evaluate_position(board, symbol)`**:

- Tham số:
  - `board`: Ma trận bàn cờ.
  - `symbol`: Giá trị quân cờ cần đánh giá.
- Trả về: `int` – Điểm đánh giá các chuỗi quân và hai đầu còn trống của `symbol`.

**`ai/Algorithm.py / Evaluate.evaluate_heuristic(board)`**:

- Trả về: Điểm chênh lệch giữa thế cờ AI và người chơi. Chỉ chấm heuristic; trạng thái thắng/hòa được xác định bằng các luật của `game`.

### 8.3. UI

#### 8.3.1. Sơ đồ module

**`ui/app.py`**:

```python
class CaroApp:
    __init__(controller)
    run()
```

#### 8.3.2. Đặc tả function

**`ui/app.py / CaroApp.__init__(controller)`**:

- Tham số:
  - `controller`: Đối tượng `GameController` mà giao diện dùng để gửi nước đi và đọc trạng thái ván.
- Chức năng:
  - Khởi tạo ứng dụng giao diện Caro. `main.py` tạo AI và controller, sau đó truyền controller vào `CaroApp`.

**`ui/app.py / CaroApp.run()`**:

- Tham số: Không có.
- Trả về: Không có.
- Chức năng: Chạy vòng lặp giao diện và xử lý sự kiện của ứng dụng.

### 8.4. Controller

#### 8.4.1. Sơ đồ module

**`controller/game_controller.py`**:

```python
class GameController:
    __init__(board_size, ai_player, win_length=5, mode="pvc")
    configure_game(board_size, mode, win_length=None)
    handle_move(row, col)
    restart_game()
```

#### 8.4.2. Đặc tả function

**`controller/game_controller.py / GameController.__init__(board_size, ai_player, win_length=5, mode="pvc")`**:

- Tham số:
  - `board_size`: Kiểu int – Kích thước bàn cờ vuông.
  - `ai_player`: Đối tượng có hàm `choose_move(board)`; chỉ bắt buộc ở chế độ `"pvc"`.
  - `win_length`: Kiểu int – Số quân liên tiếp cần để thắng.
  - `mode`: Kiểu str – Chế độ chơi, `"pvp"` (người với người) hoặc `"pvc"` (người với máy).
- Trả về: Đối tượng `GameController`.
- Chức năng: Khởi tạo bàn cờ và trạng thái ván chơi. `board_size` phải lớn hơn hoặc bằng `win_length`; `mode` phải là `"pvp"` hoặc `"pvc"`.

**`controller/game_controller.py / GameController.configure_game(board_size, mode, win_length=None)`**:

- Tham số: `board_size` là kích thước bàn cờ (số nguyên dương); `mode` là `"pvp"` hoặc `"pvc"`; `win_length` là số quân liên tiếp cần để thắng, nếu không truyền vào thì giữ nguyên giá trị hiện tại.
- Trả về: Không có.
- Chức năng: Cập nhật kích thước bàn cờ, chế độ chơi và điều kiện thắng, sau đó khởi động lại ván. `board_size` phải lớn hơn hoặc bằng `win_length`.

**`controller/game_controller.py / GameController.handle_move(row, col)`**:

- Tham số: `row`, `col` là chỉ số hàng và cột của nước đi, đánh số từ `0`.
- Trả về: `bool` – `True` nếu nước đi được chấp nhận, ngược lại `False`.
- Chức năng: Tiếp nhận nước đi; ở chế độ `"pvc"` xử lý lượt người và lượt AI, ở chế độ `"pvp"` xử lý lượt của người chơi hiện tại.

**`controller/game_controller.py / GameController.restart_game()`**:

- Tham số: Không có.
- Trả về: Không có.
- Chức năng: Xóa các nước đi và đưa trạng thái ván về ban đầu.

Giao diện gọi `handle_move()` để controller xử lý nước đi; ở chế độ `"pvc"`, controller tự gọi AI sau nước đi của người chơi. Tác vụ này chạy trên luồng nền để hoạt ảnh và cửa sổ vẫn phản hồi. Giao diện đọc các thuộc tính trạng thái công khai của controller gồm `board`, `current_player`, `winner`, `game_over`, `is_draw`, `HUMAN_PLAYER` và `COMPUTER_PLAYER`; giao diện không tự tạo bàn cờ hoặc kiểm tra luật thắng. Ô trống trên bàn cờ được biểu diễn bằng `"-"`.
