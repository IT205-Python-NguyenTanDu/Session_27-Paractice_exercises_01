from abc import ABC, abstractmethod

class BaseAccount(ABC):

    bank_name = "Vietcombank"

    def __init__(self, account_number, owner_name, initial_balance=0):
        self.__balance = initial_balance
        self._account_number = account_number
        self._owner_name = owner_name

    @property
    def balance(self):
        return self.__balance

    @balance.setter
    def balance(self, value):
        self.__balance = value

    def _set_balance(self, value):
        self.__balance = value

    @property
    def owner_name(self):
        return self._owner_name

    @owner_name.setter
    def owner_name(self, value):
        self._owner_name = " ".join(value.strip().upper().split())

    @abstractmethod
    def deposit(self, amount):
        pass

    @abstractmethod
    def withdraw(self, amount):
        pass

    def __add__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance + other.balance

    def __lt__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance < other.balance

    @staticmethod
    def validate_account_number(account_number):
        return account_number.isdigit() and len(account_number) == 10

    @classmethod
    def update_bank_name(cls, new_name):
        cls.bank_name = new_name

    def __str__(self):
        return (
            f"Loai tai khoan : {self.__class__.__name__}\n"
            f"Ngan hang      : {self.bank_name}\n"
            f"So tai khoan   : {self._account_number}\n"
            f"Chu tai khoan  : {self._owner_name}\n"
            f"So du          : {self.balance:,.0f} VND"
        )


class SavingsAccount(BaseAccount):

    EARLY_WITHDRAWAL_FEE = 0.02

    def __init__(self, account_number, owner_name, interest_rate, initial_balance=0):
        super().__init__(account_number, owner_name, initial_balance)
        self.interest_rate = interest_rate

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("So tien nap phai lon hon 0.")
        self._set_balance(self.balance + amount)

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("So tien rut phai lon hon 0.")
        fee = amount * self.EARLY_WITHDRAWAL_FEE
        total = amount + fee
        if total > self.balance:
            raise ValueError("So du khong du de thuc hien giao dich (ke ca phi phat).")
        self._set_balance(self.balance - total)
        return fee

    def apply_interest(self):
        interest = self.balance * self.interest_rate
        self._set_balance(self.balance + interest)
        return interest

    def __str__(self):
        return super().__str__() + f"\nLai suat       : {self.interest_rate * 100:.1f}% / nam"


class CreditAccount(BaseAccount):

    def __init__(self, account_number, owner_name, credit_limit, initial_balance=0):
        super().__init__(account_number, owner_name, initial_balance)
        self.credit_limit = credit_limit

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("So tien nap/tra no phai lon hon 0.")
        self._set_balance(self.balance + amount)

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("So tien rut phai lon hon 0.")
        if self.balance - amount < -self.credit_limit:
            raise ValueError("Vuot qua han muc thau chi cho phep.")
        self._set_balance(self.balance - amount)

    def __str__(self):
        return super().__str__() + f"\nHan muc tin dung: {self.credit_limit:,.0f} VND"


class DigitalPremiumMixin:

    CASHBACK_RATE = 0.01
    CASHBACK_THRESHOLD = 5_000_000

    def cashback_reward(self, amount):
        if amount > self.CASHBACK_THRESHOLD:
            reward = amount * self.CASHBACK_RATE
            self._set_balance(self.balance + reward)
            return reward
        return 0


class HybridAccount(SavingsAccount, DigitalPremiumMixin):

    def __init__(self, account_number, owner_name, interest_rate, initial_balance=0):
        super().__init__(account_number, owner_name, interest_rate, initial_balance)

    def deposit(self, amount):
        super().deposit(amount)
        reward = self.cashback_reward(amount)
        return reward


class VNPayGateway:

    def execute_pay(self, account, amount):
        print(f"  [He thong VNPay]: Dang ket noi toi tai khoan {account._account_number}...")
        account.withdraw(amount)
        print("  Xac thuc thanh toan bang Duck Typing thanh cong!")


class ViettelMoneyGateway:

    def execute_pay(self, account, amount):
        print(f"  [He thong Viettel Money]: Dang ket noi toi tai khoan {account._account_number}...")
        account.withdraw(amount)
        print("  Xac thuc thanh toan bang Duck Typing thanh cong!")


def process_payment(payment_gateway, account, amount):
    try:
        payment_gateway.execute_pay(account, amount)
    except AttributeError:
        print("  [Loi] Cong thanh toan khong hop le hoac chua duoc tich hop.")


accounts = []
current_account = None


def find_account(account_number):
    for acc in accounts:
        if acc._account_number == account_number:
            return acc
    return None


def menu_open_account():
    global current_account
    print("\n--- CHON LOAI TAI KHOAN ---")
    print("1. Savings Account (Tai khoan Tiet kiem)")
    print("2. Credit Account  (Tai khoan Tin dung)")
    print("3. Hybrid Account  (Tai khoan Da nang)")
    account_type = input("Chon loai tai khoan (1-3): ").strip()

    account_number = input("Nhap so tai khoan 10 chu so: ").strip()
    if not BaseAccount.validate_account_number(account_number):
        print("So tai khoan khong hop le! Phai gom dung 10 chu so.")
        return

    if find_account(account_number):
        print("So tai khoan da ton tai trong he thong.")
        return

    raw_name = input("Nhap ten chu tai khoan: ")
    owner_name = " ".join(raw_name.strip().upper().split())

    try:
        if account_type == "1":
            rate = float(input("Nhap lai suat nam (vi du 0.05): "))
            acc = SavingsAccount(account_number, owner_name, rate)
            print(f"\nMo tai khoan Tiet kiem thanh cong!")
        elif account_type == "2":
            limit = float(input("Nhap han muc tin dung (VND): "))
            acc = CreditAccount(account_number, owner_name, limit)
            print(f"\nMo tai khoan Tin dung thanh cong!")
        elif account_type == "3":
            rate = float(input("Nhap lai suat nam (vi du 0.05): "))
            acc = HybridAccount(account_number, owner_name, rate)
            print(f"\nMo tai khoan Hybrid thanh cong!")
        else:
            print("Lua chon khong hop le.")
            return
    except ValueError as e:
        print(f"[Loi] {e}")
        return

    acc.owner_name = raw_name
    accounts.append(acc)
    current_account = acc
    print(f"Chu tai khoan: {acc.owner_name}")


def menu_view_info():
    if current_account is None:
        print("\nHe thong chua co thong tin tai khoan. Vui long mo tai khoan o Chuc nang 1 truoc.")
        return
    print("\n--- THONG TIN TAI KHOAN HIEN TAI ---")
    print(current_account)
    print("\n--- MRO (Method Resolution Order) ---")
    mro_names = [cls.__name__ for cls in type(current_account).__mro__]
    print(" -> ".join(mro_names))


def menu_transaction():
    global current_account
    if current_account is None:
        print("\nChua co tai khoan. Vui long mo tai khoan truoc.")
        return
    print("\n--- GIAO DICH NAP / RUT TIEN ---")
    print("1. Nap tien")
    print("2. Rut tien")
    choice = input("Chon giao dich (1-2): ").strip()
    try:
        amount = float(input("Nhap so tien: ").replace(",", ""))
        if choice == "1":
            if isinstance(current_account, HybridAccount):
                reward = current_account.deposit(amount)
                print(f"\nNap tien thanh cong!")
                if reward > 0:
                    print(f"[Uu dai Premium]: Ban duoc hoan tien 1% ({reward:,.0f} VND) vao tai khoan!")
                print(f"So du moi: {current_account.balance:,.0f} VND")
            else:
                current_account.deposit(amount)
                print(f"\nNap tien thanh cong!")
                print(f"So du moi: {current_account.balance:,.0f} VND")
        elif choice == "2":
            if isinstance(current_account, SavingsAccount) and not isinstance(current_account, HybridAccount):
                fee = current_account.withdraw(amount)
                print(f"\nRut tien thanh cong!")
                print(f"So tien rut      : {amount:,.0f} VND")
                print(f"Phi phat rut som (2%): {fee:,.0f} VND")
                print(f"So du con lai     : {current_account.balance:,.0f} VND")
            else:
                current_account.withdraw(amount)
                print(f"\nRut tien thanh cong!")
                print(f"So tien rut      : {amount:,.0f} VND")
                print(f"So du hien tai   : {current_account.balance:,.0f} VND")
        else:
            print("Lua chon khong hop le.")
    except ValueError as e:
        print(f"\n[Loi giao dich] {e}")


def menu_apply_interest():
    if current_account is None:
        print("\nChua co tai khoan. Vui long mo tai khoan truoc.")
        return
    if isinstance(current_account, SavingsAccount):
        print("\n--- TINH LAI DINH KY ---")
        balance_before = current_account.balance
        interest = current_account.apply_interest()
        print(f"So du truoc tinh lai : {balance_before:,.0f} VND")
        print(f"Lai suat nam         : {current_account.interest_rate * 100:.1f}%")
        print(f"Tien lai nhan duoc   : +{interest:,.0f} VND")
        print(f"So du moi sau lai    : {current_account.balance:,.0f} VND")
    else:
        print("\nTai khoan Tin dung khong ho tro tinh lai tiet kiem.")


def menu_overloading():
    if current_account is None:
        print("\nChua co tai khoan. Vui long mo tai khoan truoc.")
        return
    if len(accounts) < 2:
        print("\nCan it nhat 2 tai khoan trong he thong de su dung chuc nang nay.")
        return

    print("\n--- DONG BO & SO SANH TAI KHOAN (OPERATOR OVERLOADING) ---")
    print(f"Tai khoan hien tai (A): {current_account.owner_name} (So du: {current_account.balance:,.0f} VND)")
    print("\nDanh sach tai khoan khac trong he thong:")
    other_accounts = [acc for acc in accounts if acc._account_number != current_account._account_number]
    for i, acc in enumerate(other_accounts, 1):
        print(f"  {i}. {acc._account_number} - {acc.owner_name} (So du: {acc.balance:,.0f} VND)")

    try:
        idx = int(input("Chon so tai khoan doi ung (B): ")) - 1
        if idx < 0 or idx >= len(other_accounts):
            print("Lua chon khong hop le.")
            return
        other = other_accounts[idx]

        total = current_account + other
        is_less = current_account < other

        print(f"\n[Ket qua So sanh (__lt__)]: ", end="")
        if is_less:
            print("So du tai khoan A NHO HON so du tai khoan B.")
        else:
            print("So du tai khoan A KHONG NHO HON so du tai khoan B.")
        print(f"[Ket qua Tong hop (__add__)]: Tong so tien so huu cua ca 2 tai khoan la: {total:,.0f} VND.")
    except (ValueError, TypeError) as e:
        print(f"[Loi] {e}")


def menu_payment():
    if current_account is None:
        print("\nChua co tai khoan. Vui long mo tai khoan truoc.")
        return
    print("\n--- THANH TOAN HOA DON QUA CONG TRUNG GIAN ---")
    print("1. Thanh toan qua VNPay")
    print("2. Thanh toan qua Viettel Money")
    choice = input("Chon cong thanh toan (1-2): ").strip()

    try:
        amount = float(input("Nhap so tien hoa don: ").replace(",", ""))
        if choice == "1":
            gateway = VNPayGateway()
        elif choice == "2":
            gateway = ViettelMoneyGateway()
        else:
            print("Lua chon khong hop le.")
            return

        process_payment(gateway, current_account, amount)
        print(f"  Tai khoan da thanh toan hoa don gia tri: {amount:,.0f} VND.")
        print(f"  So du moi: {current_account.balance:,.0f} VND.")
    except ValueError as e:
        print(f"\n[Loi thanh toan] {e}")


def select_current_account():
    global current_account
    if not accounts:
        print("Chua co tai khoan nao trong he thong.")
        return
    print("\nDanh sach tai khoan:")
    for i, acc in enumerate(accounts, 1):
        print(f"  {i}. {acc._account_number} - {acc.owner_name} ({acc.__class__.__name__})")
    try:
        idx = int(input("Chon tai khoan lam viec (so thu tu): ")) - 1
        if 0 <= idx < len(accounts):
            current_account = accounts[idx]
            print(f"Da chon tai khoan: {current_account.owner_name}")
        else:
            print("Lua chon khong hop le.")
    except ValueError:
        print("Vui long nhap so nguyen hop le.")


def main():
    while True:
        print("\n===== VIETCOMBANK DIGIBANK PRO SIMULATOR =====")
        print("1. Mo tai khoan moi (Chon loai tai khoan)")
        print("2. Xem thong tin & Kiem tra thu tu ke thua (MRO)")
        print("3. Giao dich Nap / Rut tien & Tinh diem thuong (Da hinh)")
        print("4. Tich luy / Ap dung lai suat dinh ky")
        print("5. Kiem tra tinh nang gop tai khoan & So sanh (Overloading)")
        print("6. Thanh toan hoa don qua Cong trung gian (Duck Typing)")
        print("7. Chon tai khoan dang lam viec")
        print("8. Thoat chuong trinh")
        print("==============================================")
        if current_account:
            print(f"Tai khoan dang chon: {current_account.owner_name} ({current_account.__class__.__name__})")
        choice = input("Chon chuc nang (1-8): ").strip()

        if choice == "1":
            menu_open_account()
        elif choice == "2":
            menu_view_info()
        elif choice == "3":
            menu_transaction()
        elif choice == "4":
            menu_apply_interest()
        elif choice == "5":
            menu_overloading()
        elif choice == "6":
            menu_payment()
        elif choice == "7":
            select_current_account()
        elif choice == "8":
            print("\nCam on da trai nghiem he thong Vietcombank Digibank Pro Simulator!")
            break
        else:
            print("Lua chon khong hop le. Vui long chon tu 1 den 8.")


if __name__ == "__main__":
    main()