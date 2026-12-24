
"""TRIN Nary"""
class Payment:
    tax_rate = 10
    def __init__(self, subtotal, discount_rate=0):
        try:
            subtotal = float(subtotal)
            discount_rate = float(discount_rate)
            if subtotal <0:
                raise ValueError("Subtotal cannot be negative!")
            if not 0<= discount_rate <= 100:
                raise ValueError("Discount rate must be between 0 and 100!")
                
            self.__subtotal = subtotal
            self.__discount_rate = discount_rate

            self.__discount = self.cal_discount()
            self.__tax = self.cal_tax()
            self.__total_amount = self.cal_payment()

        except (ValueError, TypeError) as error:
            raise ValueError(f"Invalid payment: {error}") from error
    
    @classmethod
    def get_tax_rate(cls):
        return cls.tax_rate
    
    @property
    def subtotal(self):
        return self.__subtotal
    
    @property
    def discount_rate(self):
        return self.__discount_rate
    
    @property
    def discount(self):
        return self.__discount
    
    @property
    def tax(self):
        return self.__tax
    
    @property
    def total_amount(self):
        return self.__total_amount
    
    def cal_discount(self):
        return self.subtotal * self.discount_rate / 100
    
    def cal_tax(self):
        amount = self.subtotal - self.discount
        return amount * self.tax_rate / 100
    
    def cal_payment(self):
        return self.subtotal - self.discount + self.tax
    
    def display_payment(self):
        print("\n ============ Payment Summary ===========")
        print(f"Subtotal                        : ${self.subtotal:.2f}")
        print(f"Discount Rate                   : {self.discount_rate}%")
        print(f"Discount                        : ${self.discount:.2f}")
        print(f"Tax ({self.get_tax_rate()}%)    : ${self.tax:.2f}")
        print("-"*50)
        print(f"Total Amount                    : ${self.total_amount:.2f}")
