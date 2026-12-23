"""Installs the package in a real LibreOffice, with an empty profile, and uses it.

    python3 tests/office.py dist/domain-expiry-dates.oxt [soffice]

Run it with a Python that has the module `uno`: the one of the system on Linux, the one inside LibreOffice elsewhere.
"""
import datetime
import os
import subprocess
import sys
import tempfile
import time

import uno

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fake  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
live = "live" in sys.argv  # asks the real registry for one real domain, to see that certificates work here
if not live:
    os.environ["DOMAIN_DATES_REGISTRIES"] = fake.start()
package = os.path.abspath(sys.argv[1])
office = sys.argv[2] if len(sys.argv) > 2 else "soffice"
folder = tempfile.mkdtemp()
profile = "-env:UserInstallation=" + uno.systemPathToFileUrl(os.path.join(folder, "profile"))
unopkg = os.path.join(os.path.dirname(office), "unopkg" + (".com" if os.name == "nt" else ""))
subprocess.run([unopkg, "add", "--suppress-license", package, profile], check=True, timeout=300)
place = "socket,host=127.0.0.1,port=2002;urp;"
process = subprocess.Popen([office, profile, "--headless", "--norestore", "--nologo", "--accept=" + place])


def connect():
    local = uno.getComponentContext()
    resolver = local.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", local)
    for _ in range(90):
        try:
            return resolver.resolve("uno:" + place + "StarOffice.ComponentContext")
        except Exception:
            time.sleep(1)
    raise SystemExit("LibreOffice did not start")


def same(found, wanted, what):
    print("ok " if found == wanted else "BAD", what, repr(found) if found == wanted else "%r, not %r" % (found, wanted))
    failures.append(what) if found != wanted else None


failures = []
context = connect()
desktop = context.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", context)
document = desktop.loadComponentFromURL("private:factory/scalc", "_blank", 0, ())
document.getCurrentController().getFrame().activate()  # without a screen, Windows makes no window the current one
sheet = document.getSheets().getByIndex(0)
cell = sheet.getCellRangeByName

menu = context.ServiceManager.createInstanceWithContext("com.arabyhost.calc.DomainDatesMenu", context)


def day(name):
    return datetime.date(1899, 12, 30) + datetime.timedelta(days=int(cell(name).getValue()))


def with_a_real_registry():
    cell("A1").setString("example.com")
    document.getCurrentController().select(cell("A1"))
    menu.trigger("dates:quiet")
    print([cell(name).getString() for name in ("B1", "C1", "D1", "E1")])
    same(day("B1") > datetime.date.today(), True, "example.com ends on " + str(day("B1")))


def with_a_pretend_registry():
    rows = (("Domain",), ("https://www.fine.test/shop",), ("soon.test",), ("sales@gone.test",), ("",), ("private.test",), ("not a domain",), ("مثال.test",))
    cell("B1:B8").setDataArray(rows)
    for formula, wanted in (("=DOMAINNAME(B2)", "fine.test"), ("=DOMAINASCII(B8)", "xn--mgbh0fb.test"), ('=DOMAINUNICODE("xn--mgbh0fb.com")', "مثال.com"),
                            ('=IFERROR(DOMAINNAME(B7);"?")', "?")):
        cell("G1").setFormula(formula)
        same(cell("G1").getString(), wanted, formula)
    cell("G1").clearContents(1023)

    document.getCurrentController().select(cell("B1:B1048576"))
    menu.trigger("dates:quiet")

    same([cell(name).getString() for name in ("C1", "D1", "E1", "F1")], ["Expires", "Days left", "Registrar", "Notes"], "the headings")
    same([day("C2"), day("C3"), day("C4")], [fake.after(200), fake.after(12), fake.after(-40)], "the dates")
    same([cell("D%d" % row).getString() for row in range(2, 9)], ["200", "12", "-40", "", "", "", "300"], "the days left")
    same(cell("D3").getFormula().replace(" ", ""), "=C3-TODAY()", "the days are a formula")
    same([cell("E2").getString(), cell("E8").getString()], ["Example Registrar, Inc.", "ArabyHost"], "the registrars")
    same([cell("F%d" % row).getString() for row in range(2, 9)], ["", "", "Ended. Its owner can still get it back, for a fee.", "",
         "The registry keeps the date private.", "This is not a domain.", ""], "the notes")
    same(cell("D2:D8").ConditionalFormat.getCount(), 2, "the colours of the days")
    same(cell("C2").getString(), fake.after(200).isoformat(), "the date is written as a date")

    cell("C2").setString("old")
    menu.trigger("dates:quiet")
    same([day("C2"), cell("G1").getString()], [fake.after(200), ""], "the second time writes in the same columns")
    document.getUndoManager().undo()
    document.getUndoManager().undo()
    document.getUndoManager().undo()
    same(cell("C1").getString() + cell("D3").getString(), "", "Undo takes it back")


(with_a_real_registry if live else with_a_pretend_registry)()
document.close(True)
try:
    desktop.terminate()
except Exception:
    pass
process.wait(60)
sys.exit("%d wrong" % len(failures) if failures else 0)
