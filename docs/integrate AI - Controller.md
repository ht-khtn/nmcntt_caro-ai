# TÀI LIỆU TÍCH HỢP AI VỚI GAME CONTROLLER

## 1. Mục đích

Tài liệu này hướng dẫn cách kết nối GameController với AI thông qua hai phương thức công khai.

Controller chỉ cần thông báo cho AI biết:

* Một nước đi hợp lệ vừa được thực hiện.
* Một ván đấu đã kết thúc và kết quả của ván đấu.

Toàn bộ quá trình trích xuất đặc trưng, quản lý Dataset, huấn luyện Model và lưu tham số đều do AI tự xử lý.

Controller không cần biết Vector, Dataset, Model hay thuật toán huấn luyện hoạt động như thế nào.

## 2. Các phương thức công khai

### 2.1. record\_game\_state(board, symbol)

**Mục đích:** Thông báo cho AI biết một nước đi hợp lệ vừa được thực hiện.

**Chữ ký hàm:**

record\_game\_state(board, symbol) -> None

**Tham số:**

| Tham số | Kiểu dữ liệu | Ý nghĩa |
| --- | --- | --- |
| board | list[list[str]] | Bàn cờ hiện tại sau khi đặt quân |
| symbol | str | Ký hiệu của người vừa đánh (PLAYER\_HUMAN hoặc PLAYER\_AI) |

**Vị trí gọi hàm:**

**Vị trí 1 – handle\_human\_move()**

Sau khi đặt quân thành công:

self.board\_model.place\_move(row, col, self.HUMAN\_PLAYER)

Controller gọi:

self.ai\_player.record\_game\_state(
 self.board,
 self.HUMAN\_PLAYER
)

**Vị trí 2 – \_handle\_ai\_move()**

Sau khi AI đặt quân thành công:

self.board\_model.place\_move(row, col, self.COMPUTER\_PLAYER)

Controller gọi:

self.ai\_player.record\_game\_state(
 self.board,
 self.COMPUTER\_PLAYER
)

**Quy định:**

* Chỉ gọi sau khi đặt quân thành công.
* Không gọi khi nước đi không hợp lệ.
* Mỗi nước đi chỉ gọi một lần.
* Phải truyền bàn cờ sau khi đã cập nhật nước đi.
* Không cần xử lý giá trị trả về.

### 2.2. learn\_from\_game(winner, is\_draw)

**Mục đích:** Thông báo cho AI biết ván đấu đã kết thúc.

**Chữ ký hàm:**

learn\_from\_game(winner, is\_draw) -> None

**Tham số:**

| Tham số | Kiểu dữ liệu | Ý nghĩa |
| --- | --- | --- |
| winner | str \| None | Người chiến thắng (PLAYER\_AI, PLAYER\_HUMAN) hoặc None |
| is\_draw | bool | True nếu ván đấu hòa, ngược lại False |

**Giá trị trả về:** None.

**Vị trí gọi hàm:**

Trong \_update\_game\_state().

Sau khi Controller xác định ván đấu kết thúc (game\_over = True), gọi:

self.ai\_player.learn\_from\_game(
 self.winner,
 self.is\_draw
)

**Quy định:**

* Chỉ gọi khi ván đấu kết thúc.
* Mỗi ván chỉ gọi một lần.
* Không gọi khi ván vẫn đang diễn ra.
* Không gọi khi người chơi đánh sai.
* Không cần xử lý giá trị trả về.

## 3. Thứ tự gọi các phương thức

Đối với mỗi nước đi hợp lệ, Controller phải thực hiện theo thứ tự:

1. Đặt quân lên bàn cờ.
2. Kiểm tra việc đặt quân có thành công hay không.
3. Nếu thành công, gọi record\_game\_state(board, symbol).
4. Kiểm tra trạng thái ván đấu bằng \_update\_game\_state().
5. Nếu ván đấu kết thúc, gọi learn\_from\_game(winner, is\_draw).

**Lưu ý:** Phải gọi record\_game\_state() trước khi gọi learn\_from\_game() để AI nhận được cả trạng thái của nước đi cuối cùng.

## 4. Trường hợp đặc biệt: AI không tìm được nước đi

Trong \_handle\_ai\_move(), nếu:

move is None

Controller cần kiểm tra bàn cờ.

Nếu bàn cờ đã đầy, đây là trường hợp hòa.

Controller thực hiện:

self.winner = None
self.game\_over = True
self.is\_draw = True

self.ai\_player.learn\_from\_game(None, True)

Không gọi record\_game\_state() trong trường hợp này vì không có nước đi mới được thực hiện.

Nếu bàn cờ chưa đầy nhưng AI không tìm được nước đi, Controller cần xử lý như một lỗi của quá trình chọn nước đi, không tự động xem đó là hòa.

## 5. Quy định tránh huấn luyện nhiều lần

Mỗi ván đấu chỉ được gọi learn\_from\_game() đúng một lần.

Controller cần bảo đảm không gọi lại phương thức này khi:

* Trạng thái thắng/thua/hòa được kiểm tra nhiều lần.
* Một nhánh xử lý kết thúc ván đấu đã thông báo kết quả.
* Một nhánh xử lý khác tiếp tục chạy sau đó.

Khi bắt đầu ván mới, Controller cần đặt lại trạng thái kiểm soát việc thông báo kết quả.

## 6. Phân chia trách nhiệm

| Công việc | GameController | AI |
| --- | --- | --- |
| Quản lý bàn cờ | Có | Không |
| Xử lý lượt chơi | Có | Không |
| Kiểm tra thắng/thua/hòa | Có | Không |
| Thông báo nước đi hợp lệ | Gọi phương thức | Tiếp nhận |
| Trích xuất Vector | Không | Có |
| Quản lý Dataset | Không | Có |
| Tạo dữ liệu huấn luyện | Không | Có |
| Huấn luyện Model | Không | Có |
| Lưu tham số Model | Không | Có |

## 7. Tổng kết API

Controller chỉ cần sử dụng hai phương thức:

self.ai\_player.record\_game\_state(board, symbol)

self.ai\_player.learn\_from\_game(winner, is\_draw)

Không cần truy cập trực tiếp vào các thuộc tính hoặc phương thức nội bộ của AI.

**Nguyên tắc thiết kế:** GameController quản lý trò chơi; AI chịu trách nhiệm học hỏi và cải thiện mô hình của chính nó.