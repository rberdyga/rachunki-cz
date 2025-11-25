import os


def generate_jpk(invoices, filename, datefrom, dateto):
    path = "jpk_out"
    if not os.path.exists(path):
        os.makedirs(path)

    file_name = path + "/" + filename + ".xml"
    file = open(file_name, 'w', encoding="utf-8")

    lines = []
    counter = 0
    brutto = 0
    cash = 0

    header = "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n" +\
            "<tns:JPK xmlns:etd=\"http://crd.gov.pl/xml/schematy/dziedzinowe/mf/2016/01/25/eD/DefinicjeTypy/\"xmlns:tns=\"http://jpk.mf.gov.pl/wzor/2017/11/13/1113/\" xmlns:xsi=\"http://www.w3.org/2001/XMLSchema-instance\">" + \
            "\n<tns:Naglowek>\n" + \
             "<tns:KodFormularza kodSystemowy=\"JPK_VAT (3)\" wersjaSchemy=\"1-1\">JPK_VAT</tns:KodFormularza>\n" + \
             "<tns:WariantFormularza>3</tns:WariantFormularza>\n" + \
             "<tns:CelZlozenia>0</tns:CelZlozenia>\n" + \
             "<tns:DataWytworzeniaJPK>2022-07-10T13:53:50</tns:DataWytworzeniaJPK>\n" + \
             "<tns:DataOd>" + str(datefrom).replace(" 00:00:00", "") + "</tns:DataOd>\n" + \
             "<tns:DataDo>" + str(dateto).replace(" 00:00:00", "") + "</tns:DataDo>\n" + \
             "<tns:NazwaSystemu>Comarch ERP Optima 2020.7.1.1805</tns:NazwaSystemu>\n" + \
             "</tns:Naglowek>\n" + \
             "<tns:Podmiot1>\n" + \
             "<tns:NIP>5372653126</tns:NIP>\n" + \
             "<tns:PelnaNazwa>BEZ PROBLEM SPÓŁKA Z OGRANICZONĄ ODPOWIEDZIALNOŚCIĄ</tns:PelnaNazwa>\n" + \
             "<tns:Email>bezproblem.polska@gmail.com</tns:Email>" + \
             "</tns:Podmiot1>\n"

    lines.append(header)

    for i in invoices:

        counter += 1

        lp = "<tns:LpZakupu>" + str(counter) + "</tns:LpZakupu>\n"
        nrk = "<tns:NrDostawcy>" + "BRAK" + "</tns:NrDostawcy>\n"
        nzwk = "<tns:NazwaDostawcy>" + i.name + "</tns:NazwaDostawcy>\n"
        adr = "<tns:AdresDostawcy>" + i.address + "</tns:AdresDostawcy>\n"
        dsp = "<tns:DowodZakupu>" + str(i.title) + "</tns:DowodZakupu>\n"
        dws = "<tns:DataZakupu>" + str(i.date_issue).replace(" 00:00:00", "") + "</tns:DataZakupu>\n"
        dwp = "<tns:DataWplywu>" + str(i.date_payment).replace(" 00:00:00", "") + "</tns:DataWplywu>\n"
        netto = "<tns:K_45>" + str(i.payout_sum) + "</tns:K_45>\n"
        vat = "<tns:K_46>" + str(0.00) + "</tns:K_46>\n"

        lines.append("<tns:ZakupWiersz>\n")
        lines.append(lp)
        lines.append(nrk)
        lines.append(nzwk)
        lines.append(adr)
        lines.append(dsp)
        lines.append(dws)
        lines.append(dwp)
        lines.append(netto)
        lines.append(vat)
        lines.append("</tns:ZakupWiersz>\n")

        brutto += i.payout_sum
        cash += i.radom_cash


    footer = "<tns:ZakupCtrl>\n" + "<tns:LiczbaWierszyZakupow>" +\
             str(counter) + "</tns:LiczbaWierszyZakupow>" +\
             "<tns:PodatekNaliczony>" + str(0.00) + "</tns:PodatekNaliczony>\n"\
             "</tns:ZakupCtrl>\n" + "</tns:JPK>"

    lines.append(footer)
    print("RACHUNKI RAZEM: ", brutto-cash, "CASH:", cash)

    file.writelines(lines)
    file.close()
