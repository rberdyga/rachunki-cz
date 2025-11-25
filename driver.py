# one single driver
class Driver:
    counter = 0

    def __init__(self):
        Driver.counter += 1
        self.number = self.counter

        self.name = "Driver"
        self.id = 0
        self.address = ""
        self.date_payment = ""
        self.found = False

        self.payout_sum = 0
        self.title = ""
        self.bank_account = ""

    def to_dict(self):
        return {
            'Lp': self.number,
            'Imię i nawisko': self.id,
            'Kwota': self.payout_sum,
            'Tytuł przelewu': self.title,
            'Data przelewu': self.date_payment,
            'Numer rachunku bankowego': self.bank_account
        }
