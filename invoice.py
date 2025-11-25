import csv
import re

class Invoice:
    counter = 0

    def __init__(self):
        Invoice.counter += 1
        self.date_issue = "2025-01-31"
        self.date_payment = "2025-01-31"
        self.number = self.counter
        self.payments_number = 0
        self.title = ""
        self.name = ""
        self.id = 0
        self.passport = ""
        self.bank_account = ""
        self.passport = ""
        self.address = 'Rusiecka 11, 03-698 Warszawa'
        self.mail = ""
        self.found = False
        self.payout_sum = 0
        self.transfers = []  # list member variable, unique to each instantiated class

        self.is_radom_cash = False
        self.radom_cash = 0

    def append(self, elem):
        self.transfers.append(elem)
        self.payments_number += 1

    def getList(self):
        return self.transfers

    def sum_up(self):
        self.payout_sum += self.radom_cash
        for position in self.transfers:
            self.payout_sum += position.amount

        self.payout_sum = round(self.payout_sum, 2)
        self.title = "R_CZ_" + str(self.number) + "_01_2025"

    def db_check(self, df):

        found = df.loc[df["id"] == self.id]

        print(found)

        if len(found) > 0:
            self.name = found["driverFullName"]
            self.bank_account = found["bankAccountNumber"].values[0]
            self.mail = found["email"].values[0]
            self.address = str(found["street"].values[0]) + " " + str(found["buildingNumber"].values[0]) + "/" + \
                           str(found["flatNumber"].values[0]) \
                           + " " + str(found["postalCode"].values[0]) + " " + str(found["town"].values[0])
            self.passport = found["idNumber"].values[0]



class Position:
    def __init__(self):
        self.title = ""
        self.amount = 0
        self.date_payment = ""
