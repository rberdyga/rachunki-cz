import csv
import os
import json
import pandas as pd
import requests

from driver import Driver
from generate_invoice import generate_invoice
from invoice import Invoice, Position
from datetime import datetime

import random

# Lista losowych czeskich imion i nazwisk
czeskie_imiona_nazwiska = [
    "Jan Novák", "Petra Svobodová", "Pavel Dvořák", "Anna Procházková", "Lukáš Král",
    "Veronika Horáková", "Tomáš Malý", "Jana Černá", "Martin Kučera", "Eva Benešová",
    "Jakub Veselý", "Tereza Němcová", "Marek Marek", "Lucie Pokorná", "Ondřej Čech",
    "Marie Blažková", "Václav Jelínek", "Barbora Kovářová", "Adam Matějka", "Eliška Havelková",
    "Filip Polák", "Zuzana Křížová", "Roman Soukup", "Alena Sýkorová", "Michal Kolář",
    "Hana Urbánková", "David Zeman", "Karolína Klímová", "Šimon Fiala", "Adéla Hrubá",
    "Matěj Kadlec", "Klára Růžičková", "Radek Holub", "Markéta Sedláčková", "Daniel Čermák",
    "Lenka Matoušková", "Josef Krejčí", "Monika Kolářová", "Patrik Toman", "Iva Doležalová",
    "Karel Pospíšil", "Simona Martínek", "Jaroslav Beránek", "Ivana Machová", "Petr Vlček",
    "Gabriela Vančurová", "Jindřich Dvořáček", "Nikola Drábková", "Vladimír Novotný",
    "Sára Vojtíšková", "Ladislav Bartoš", "Michaela Hejnová", "Aleš Zajíc", "Denisa Říhová",
    "Dominik Šimánek", "Kateřina Horká", "Stanislav Řezníček", "Iveta Plachá", "Tomáš Krupička",
    "Kristýna Burešová", "Libor Pavlík", "Alžběta Langerová", "Roman Švec", "Lucie Pešková",
    "Miloš Jelínek", "Veronika Dlouhá", "Jirka Kořínek", "Tereza Hájková", "Richard Hrubý",
    "Radim Konečný", "Nela Černochová", "Viktor Řehák", "Andrea Šafránková", "Rostislav Vašek",
    "Martina Benešová", "Emil Turek", "Naděžda Hrušková", "Pavel Suchý", "Ema Tománková",
    "Dominika Urbanová", "Luboš Holeček", "Linda Zahradníková", "Antonín Mikuláš",
    "Marcela Hradilová", "Otakar Vlasák", "Kamila Ondráčková", "Stanislava Štěpánová",
    "Věra Švecová", "Jaromír Kučerka", "Adriana Havlíčková", "Bohuslav Hanuš", "Elena Růžičková",
    "Kristian Mareček", "Nikola Veselá", "Kamil Sláma", "Božena Stará", "Dominika Bílá",
    "Oldřich Vlk", "Rudolf Holý", "Šárka Tomášová", "Vilém Richter", "Radka Řeháková",
    "Miroslav Kolman", "Ladislava Fialová", "Milan Vávra", "Renata Holubová", "František Bartoš",
    "Ivona Štěpánková", "Břetislav Hájek", "Soňa Sedláková", "Aleš Vondra", "Gabriela Novotná",
    "Zbyněk Doležal", "Daniela Marečková", "Vojtěch Souček", "Blanka Čechová", "Arnošt Vávra",
    "Iveta Pokorná", "Bohumil Horák", "Lada Benešová", "Radek Matoušek", "Hedvika Malá",
    "Kryštof Zeman", "Silvie Klímová", "Otakar Dolejš", "Miluše Fialová", "Hynek Holub",
    "Helena Králová", "Roman Hrubý", "Jitka Veselá", "Radovan Procházka", "Jarmila Dvořáková",
    "Jaroslav Kratochvíl", "Dana Švecová", "Štefan Bláha", "Ludmila Havlíčková", "Kamil Beran",
    "Vlastimil Marek", "Milada Pospíšilová", "Vít Kadlec", "Hana Zajícová", "Václav Bureš"
]


def get_logged_in_session():
    # Tworzenie sesji
    session = requests.Session()
    url_initial = "https://portal.ravapi.eu"

    # Wysyłanie GET do uzyskania cookies, w tym XSRF tokena i connect.sid
    initial_resp = session.get(url_initial)

    xsrf_token = session.cookies.get('XSRF-TOKEN')
    connect_sid = session.cookies.get('connect.sid')

    if not xsrf_token or not connect_sid:
        raise Exception("Nie udało się uzyskać XSRF tokena lub connect.sid")

    # Logowanie
    url_login = "https://portal.ravapi.eu/api/login"
    headers = {
        "Content-Type": "application/json",
        "X-XSRF-TOKEN": xsrf_token
    }

    login_data = {
        "email": "licencje@ravapi.pl",
        "password": "hasloravapi123#"
    }

    login_resp = session.post(url_login, headers=headers, json=login_data)

    if login_resp.status_code != 200:
        raise Exception(f"Logowanie nie powiodło się: {login_resp.status_code}")

    # Weryfikacja czy access_token i refresh_token są dostępne w cookies
    access_token = session.cookies.get('access_token')
    refresh_token = session.cookies.get('refresh_token')

    if not access_token or not refresh_token:
        raise Exception("Nie udało się uzyskać access_token lub refresh_token")

    # Zwrócenie zalogowanej sesji
    return session


def get_db_data(records, skip, session):
    url = "https://portal.ravapi.eu/api/Drivers/GetAll"

    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json"
    }

    data = {
        "skip": skip,
        "take": records,
        "propertiesNames": ["Id", "Email", "FirstName", "LastName", "PhoneNumber", "Pesel", "idNumber",
                            "PostalCode", "Town", "FlatNumber", "Street", "BuildingNumber",
                            "TaxOffice", "NfzOrganizationId", "Pesel", "BankAccountNumber"],
        "sortItems": [
            {
                "propertyName": "id",  # Nazwa pola do sortowania
                "sortDirection": 1  # 1 dla rosnącego, -1 dla malejącego
            }
        ]
    }

    # Debugowanie wysyłanych danych
    #print(f"Wysyłanie zapytania POST do: {url}")
    #print(f"Nagłówki: {headers}")
    #print(f"Body: {json.dumps(data)}")

    # Wysyłanie żądania POST do API używając istniejącej sesji
    resp = session.post(url, headers=headers, data=json.dumps(data))

    # Debugowanie odpowiedzi
    #print(f"Status odpowiedzi: {resp.status_code}")
    #print(f"Treść odpowiedzi: {resp.text}")

    if resp.status_code != 200:
        raise Exception(f"Nie udało się pobrać danych: {resp.status_code}")

    return pd.json_normalize(resp.json()["result"]["items"])


def bank_data(dlist):
    df = csv.reader(open('data/processed 2025/styczeń wychodzące2.csv', encoding='utf-8'))

    for row in df:
        driver = Driver()

        driver.id = row[9]
        driver.payout_sum = abs(float(row[3]))
        driver.date_issue = datetime.strptime(row[1], '%d.%m.%Y')
        driver.date_payment = datetime.strptime(row[0], '%d.%m.%Y')
        driver.title = row[7]

        dlist.append(driver)


transfers = []
bank_data(transfers)

# csv
variables = transfers[0].__dict__.keys()

date_period = '01-2025'

df = pd.DataFrame.from_records([d.to_dict() for d in transfers])
df = df.sort_values(by=['Imię i nawisko'])
df.to_csv('csv-' + date_period + '.csv', sep=',', index=False)

invs = []
names = []
dbs = []
session = get_logged_in_session()

for i in range(0, 60):
    dbs.append(get_db_data(1000, i*1000, session))

datab = pd.concat(dbs, ignore_index=True)

df = csv.reader(open('csv-' + date_period + '.csv', encoding='utf-8'))

for row in df:

    if row[0] != 'Lp':
        if row[1] in names:
            for i in invs:
                if i.name == row[1] and i.name != '' and i.name != ' ':
                    pos = Position()
                    pos.title = row[3]
                    pos.amount = float(row[2])
                    pos.date_payment = row[4]

                    i.append(pos)
        else:
            inv = Invoice()
            inv.id = row[1]

            inv.db_check(datab)

            pos = Position()
            pos.title = row[3]
            pos.amount = float(row[2])
            pos.date_payment = row[4]

            inv.append(pos)
            invs.append(inv)
            names.append(inv.name)

file_name = "spis_rachunkow" + date_period + ".txt"
t = open(file_name, 'w')
file = t
lines = []

for i in invs:
    i.sum_up()
    generate_invoice(i)

    lines.append(i.name + " " + i.title + " " + str(i.payout_sum) + " " + str(i.payments_number) + "\n")

file.writelines(lines)
file.close()
