
"""TRIN Nary"""
class Payment:
    tax_rate = 10
    def __init__(self, subtotal, discount_rate=0):
        self.subtotal = subtotal
        self.discount_rate = discount_rate

        self.discount = self.cal_discount()
        self.tax = self.cal_tax()
        self.total_amount = self.cal_payment()

    def cal_discount(self):
        return self.subtotal * self.discount_rate / 100
    
    def cal_tax(self):
        amount = self.subtotal - self.discount
        return amount * self.tax_rate / 100
    
    def cal_payment(self):
        return self.subtotal - self.discount + self.tax
    
    def display_payment(self):
        print("\n ============ Payment Summary ===========")
        print(f"Subtotal        : ${self.subtotal:.2f}")
        print(f"Discount Rate   : {self.discount_rate}%")
        print(f"Discount        : ${self.discount:.2f}")
        print(f"Tax (10%)       : ${self.tax:.2f}")
        print("-"*50)
        print(f"Total Amount    : ${self.total_amount:.2f}")
