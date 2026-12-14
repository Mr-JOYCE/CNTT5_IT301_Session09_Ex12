"""Mục "Sản phẩm đã xem gần đây" trên ứng dụng Tiki, dùng deque có giới hạn."""


from collections import deque
from itertools import islice


class RecentlyViewed:
    """Giữ tối đa limit sản phẩm đã xem gần nhất, mới nhất trước; xem lại sản phẩm đã có thì đưa nó lên đầu."""

    def __init__(self, limit):
        if type(limit) is not int or limit < 1:
            raise ValueError("Giới hạn phải là số nguyên dương")
        self._items = deque(maxlen=limit)          # mới nhất ở bên trái

    def view(self, product):
        """Ghi nhận khách vừa xem product (mã đã bỏ khoảng trắng hai đầu và đổi sang chữ in hoa)."""
        code = product.strip().upper()
        if not code:
            return
        if self._items and self._items[0] == code:
            return
        # Chỉ duyệt một lần để gỡ nếu đã có (O(N) với N = limit nhỏ), rồi chèn trái O(1)
        try:
            self._items.remove(code)
        except ValueError:
            pass
        # deque(maxlen=limit) tự động bỏ phần tử cũ nhất ở bên phải khi đầy trong O(1)
        self._items.appendleft(code)

    def items(self):
        """List mã sản phẩm, mới nhất trước."""
        return list(self._items)

    def set_limit(self, limit):
        """Đổi giới hạn; giới hạn nhỏ hơn thì chỉ giữ các sản phẩm mới nhất."""
        if type(limit) is not int or limit < 1:
            raise ValueError("Giới hạn phải là số nguyên dương")
        # Lấy tối đa limit phần tử đầu (mới nhất ở bên trái), không để deque tự cắt mất đầu trái
        self._items = deque(islice(self._items, limit), maxlen=limit)

    def clear(self):
        """Xóa toàn bộ lịch sử xem."""
        self._items.clear()


if __name__ == "__main__":
    history = RecentlyViewed(3)
    for product in ("SP01", "sp02", " SP03 ", "SP04", "SP02", "   "):
        history.view(product)
        print(f"Xem {product!r:9} -> {history.items()}")
    history.set_limit(2)
    print("Giới hạn 2:", history.items())
    history.set_limit(5)
    history.view("SP09")
    print("Giới hạn 5, xem SP09:", history.items())
