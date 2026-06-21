from abc import ABC, abstractmethod

class DigitalPremiumMixin:
    def cashback_reward(self, amount):
        if amount > 5000000:
            return amount * 0.01
        return 0

class BaseAccount(ABC):
    bank_name = "Vietcombank"

    def __init__(self, account_number, owner):
        self.account_number = account_number
        self.owner = owner.upper().strip()
        self.__balance = 0.0

    @property
    def balance(self):
        return self.__balance

    @balance.setter
    def balance(self, value):
        self.__balance = value

    @staticmethod
    def validate_account_number(account_number):
        if not (len(account_number) == 10 and account_number.isdigit()):
            raise ValueError("Số tài khoản không hợp lệ! Phải gồm đúng 10 chữ số.")
        return True

    @classmethod
    def update_bank_name(cls, new_name):
        cls.bank_name = new_name

    @abstractmethod
    def deposit(self, amount): pass

    @abstractmethod
    def withdraw(self, amount): pass

    def __add__(self, other):
        if isinstance(other, BaseAccount):
            return self.balance + other.balance
        raise TypeError("Đối tượng không phải tài khoản.")

    def __lt__(self, other):
        if isinstance(other, BaseAccount):
            return self.balance < other.balance
        raise TypeError("Đối tượng không phải tài khoản.")

class SavingsAccount(BaseAccount):
    def __init__(self, account_number, owner, interest_rate):
        super().__init__(account_number, owner)
        self.interest_rate = interest_rate

    def deposit(self, amount):
        self.balance += amount

    def withdraw(self, amount):
        fee = amount * 0.02
        if self.balance >= (amount + fee):
            self.balance -= (amount + fee)
            return fee
        raise ValueError("Số dư không đủ cho giao dịch và phí phạt.")

    def apply_interest(self):
        self.balance += self.balance * self.interest_rate

class CreditAccount(BaseAccount):
    def __init__(self, account_number, owner, credit_limit):
        super().__init__(account_number, owner)
        self.credit_limit = credit_limit

    def deposit(self, amount):
        self.balance += amount

    def withdraw(self, amount):
        if (self.balance - amount) < -self.credit_limit:
            raise ValueError("Vượt quá hạn mức thấu chi.")
        self.balance -= amount

class HybridAccount(SavingsAccount, DigitalPremiumMixin):
    def __init__(self, account_number, owner, interest_rate):
        super().__init__(account_number, owner, interest_rate)

class VNPayGateway:
    def execute_pay(self, account, amount):
        account.withdraw(amount)
        print(f"Thanh toán {amount} qua VNPay thành công.")

class ViettelMoneyGateway:
    def execute_pay(self, account, amount):
        account.withdraw(amount)
        print(f"Thanh toán {amount} qua ViettelMoney thành công.")

def main():
    accounts = []
    current_account = None

    while True:
        print("\n===== VIETCOMBANK DIGIBANK PRO =====")
        print("1. Mở tài khoản | 2. Xem thông tin | 3. Giao dịch | 4. Lãi suất | 5. Gộp/So sánh | 6. Thanh toán | 7. Thoát")
        choice = input("Chọn: ")

        try:
            if choice == "1":
                t = input("Loại (1: Savings, 2: Credit, 3: Hybrid): ")
                num = input("Số TK: ")
                BaseAccount.validate_account_number(num)
                name = input("Tên: ")
                if t == "1": acc = SavingsAccount(num, name, 0.06)
                elif t == "2": acc = CreditAccount(num, name, 20000000)
                else: acc = HybridAccount(num, name, 0.06)
                accounts.append(acc)
                current_account = acc
                print("Mở thành công!")

            elif choice == "2":
                if not current_account: print("Chưa chọn tài khoản.")
                else:
                    print(f"Chủ: {current_account.owner} | MRO: {[c.__name__ for c in type(current_account).mro()]}")

            elif choice == "3":
                amt = float(input("Số tiền: "))
                if input("1. Nạp, 2. Rút: ") == "1":
                    current_account.deposit(amt)
                    if isinstance(current_account, HybridAccount):
                        print(f"Hoàn tiền: {current_account.cashback_reward(amt)}")
                else: current_account.withdraw(amt)
            
            elif choice == "4":
                if hasattr(current_account, 'apply_interest'): current_account.apply_interest()
                else: print("Không hỗ trợ lãi suất.")

            elif choice == "5":
                if len(accounts) < 2: print("Cần ít nhất 2 tài khoản.")
                else:
                    other = accounts[0]
                    print(f"So sánh: {current_account < other} | Tổng: {current_account + other}")

            elif choice == "6":
                amt = float(input("Số tiền hóa đơn: "))
                VNPayGateway().execute_pay(current_account, amt)
            
            elif choice == "7": break
        except Exception as e:
            print(f"Lỗi: {e}")
main()