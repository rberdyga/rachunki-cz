import os

from reportlab.lib.pagesizes import letter
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas


def generate_invoice(driver):
    pdfmetrics.registerFont(TTFont('FreeSans', "../fonts/FreeSans/FreeSans.ttf"))
    pdfmetrics.registerFont(TTFont('FreeSans-Bold', "../fonts/FreeSans/FreeSansBold.ttf"))

    pdf_name = str(driver.title) + ".pdf"

    if driver.is_radom_cash:
        path = "rachunki_gotowka"
    else:
        path = "rachunki"
    save_name = os.path.join(path, pdf_name)

    if not os.path.exists(path):
        os.makedirs(path)

    c = canvas.Canvas(save_name, pagesize=letter)
    c.setFont("FreeSans-Bold", 10)
    position = 730

    c.drawString(400, position, "Praha, " + str(driver.date_issue).replace(" 00:00:00", ""))
    position -= 15
    c.drawString(401, position, "Datum vystavení: " + str(driver.date_issue).replace(" 00:00:00", ""))
    position -= 30

    c.setFont("FreeSans-Bold", 12)
    c.drawString(80, position, "Dodavatel")
    c.setFont("FreeSans", 10)
    position -= 20
    c.drawString(80, position, driver.name)
    position -= 15
    c.drawString(80, position, driver.address)
    if driver.passport != '1':
        position -= 15
        c.drawString(80, position, "Numer dokumentu lub PESEL: " + str(driver.passport))
    c.drawString(80, position, driver.bank_account)

    position -= 30
    c.setFont("FreeSans-Bold", 12)
    c.drawString(80, position, "Odběratel")
    c.setFont("FreeSans", 10)
    position -= 20
    c.drawString(80, position, "Bez Problem RAVAPI s.r.o.")
    position -= 15
    c.drawString(80, position, "Vlkova 532/8, 130 00 Praha, Česká republika")
    position -= 15
    c.drawString(80, position, "IČ: 14381575")

    position -= 50
    c.setFont("FreeSans-Bold", 14)
    c.drawString(200, position, "účet № " + str(driver.title))

    c.setFont("FreeSans", 10)
    position -= 35
    c.drawString(100, position, "Označení dodávky")
    c.drawString(220, position, "Počet m. j.")
    c.drawString(310, position, "Cena za m.j.")
    c.drawString(410, position, "Celkem")
    position -= 15

    c.line(100, position, 525, position)
    position -= 15
    c.drawString(100, position, "SMLOUVA O VÝPŮJČENÍ")
    c.drawString(240, position, "1")
    c.drawString(310, position, str(driver.payout_sum))
    c.drawString(410, position, str(driver.payout_sum))
    position -= 15
    c.drawString(100, position, "KURÝRNÍHO ZAŘÍZENÍ")
    position -= 10

    c.line(100, position, 525, position)
    position -= 20
    c.setFont("FreeSans-Bold", 10)
    c.drawString(310, position, "Celkem k úhradě:")
    c.drawString(410, position, str(driver.payout_sum))

    if position < 150:
        c.showPage()
        position = 760

    position -= 50
    c.setFont("FreeSans", 10)
    c.drawString(80, position, "Podkladem pro vystavení účtu je nájemní smlouva uzavřená mezi Půjčitel i vypůjčitel.")
    position -= 15
    c.drawString(80, position,
                 "Byla stanovena míra využití předmětu nájmu a tato účet byl vystavena ústně")
    position -= 15
    c.drawString(80, position, "ujednání mezi stranami před každou platbou a byla vzájemně přijata.")

    if position < 150:
        c.showPage()
        position = 760

    position -= 30
    c.setFont("FreeSans-Bold", 11)
    c.drawString(80, position, "Způsob platby:")
    c.drawString(180, position, "Převodem")

    position -= 15
    c.setFont("FreeSans", 8)

    iterator_pos = 1
    for pos in driver.transfers:
        position -= 15
        if position < 90:
            c.showPage()
            c.setFont("FreeSans", 8)
            position = 715

        c.drawString(100, position, str(iterator_pos) + ". denní převod " + pos.date_payment + " pro hodnotu: " +\
                   str(pos.amount) + ", titul: " + pos.title)

        iterator_pos += 1
    
    position -= 15
    c.setFont("FreeSans", 8)
    iterator_pos = 1
    if driver.is_radom_cash:
        position -= 15
        c.drawString(100, position, str(iterator_pos) + ". pobrana gotówka na kwotę: " + \
                     str(driver.payout_sum))
        iterator_pos += 1

    position -= 25
    if position < 90:
        c.showPage()
        position = 715

    c.setFont("FreeSans-Bold", 11)
    c.drawString(80, position, "Datum splatnosti")
    c.setFont("FreeSans", 11)
    c.drawString(200, position, driver.date_payment)
    position -= 18
    c.setFont("FreeSans-Bold", 11)
    c.drawString(80, position, "Bankovní účet:")
    c.setFont("FreeSans", 11)
    c.drawString(200, position, driver.bank_account)

    position -= 30
    if position < 90:
        c.showPage()
        position = 715

    c.setFont("FreeSans-Bold", 12)
    c.drawString(80, position, "Zaplaceno:")
    c.setFont("FreeSans", 12)
    c.drawString(200, position, str(driver.payout_sum))
    position -= 30

    if position < 70:
        c.showPage()
        position = 715

    c.setFont("FreeSans", 8)
    c.drawString(80, position, "Dokument vyhotovený elektronick. Nevyžaduje razítko a podpis.")

    c.showPage()
    c.save()