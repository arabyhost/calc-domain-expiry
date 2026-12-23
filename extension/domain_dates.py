"""Domain Expiry Dates: the functions of Calc and the command of the menu."""
import unohelper
from com.arabyhost.calc import XDomainDates
from com.sun.star.awt.MessageBoxType import INFOBOX, WARNINGBOX
from com.sun.star.beans import PropertyValue
from com.sun.star.lang import IllegalArgumentException, Locale, XLocalizable, XServiceInfo
from com.sun.star.task import XJobExecutor

from arabyhost_domain_dates import names, registry, sheet, texts

FUNCTIONS = "com.arabyhost.calc.DomainDates"
COMMANDS = "com.arabyhost.calc.DomainDatesMenu"
REGISTRIES = registry.Registries()


def interface_language(context):
    provider = context.ServiceManager.createInstanceWithContext("com.sun.star.configuration.ConfigurationProvider", context)
    access = provider.createInstanceWithArguments("com.sun.star.configuration.ConfigurationAccess",
                                                  (PropertyValue("nodepath", 0, "/org.openoffice.Setup/L10N", 0),))
    return (access.getPropertyValue("ooLocale") or "en")[:2]


class Functions(unohelper.Base, XDomainDates, XServiceInfo, XLocalizable):
    def __init__(self, context, *_):
        self.locale = Locale()

    # DOMAINNAME, DOMAINASCII, DOMAINUNICODE
    def domainName(self, text):
        return self.usable(lambda: names.host(text))

    def domainAscii(self, text):
        return self.usable(lambda: names.ascii_name(names.host(text)))

    def domainUnicode(self, text):
        return self.usable(lambda: names.native_name(names.host(text)))

    def usable(self, work):
        try:
            return work()
        except names.Wrong as wrong:
            raise IllegalArgumentException("no domain in " + str(wrong), self, 0)

    def setLocale(self, locale):
        self.locale = locale

    def getLocale(self):
        return self.locale

    def getImplementationName(self):
        return FUNCTIONS

    def supportsService(self, name):
        return name in self.getSupportedServiceNames()

    def getSupportedServiceNames(self):
        return ("com.sun.star.sheet.AddIn", FUNCTIONS)


class Commands(unohelper.Base, XJobExecutor, XServiceInfo):
    """service:com.arabyhost.calc.DomainDatesMenu?dates, or ?dates:quiet from a macro of your own, which shows no window"""

    def __init__(self, context, *_):
        self.context = context

    def trigger(self, command):
        desktop = self.context.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", self.context)
        document, frame = desktop.getCurrentComponent(), desktop.getCurrentFrame()
        if command.partition(":")[0] != "dates" or document is None or not hasattr(document, "getSheets"):
            return
        language, quiet = interface_language(self.context), command.endswith(":quiet")
        try:
            chosen = sheet.Selection(document, language)
            answers = self.ask(frame, language, [name for _, name in chosen.rows if name])
            found, without, soon = sheet.write(chosen, answers)
        except (sheet.Refused, registry.Unreachable) as refused:
            if not quiet:
                self.tell(frame, language, str(refused) or texts.say(language, "offline"), True)
            return
        if not quiet:
            lines = [texts.say(language, "done") % found]
            lines += [texts.say(language, "soon") % soon] if soon else []
            lines += [texts.say(language, "without") % without] if without else []
            self.tell(frame, language, "\n".join(lines), bool(soon))

    def ask(self, frame, language, wanted):
        if not wanted:
            return {}
        bar = frame.createStatusIndicator()
        bar.start(texts.say(language, "asking"), len(set(wanted)))
        try:
            return REGISTRIES.ask_all(wanted, bar.setValue)
        finally:
            bar.end()

    def tell(self, frame, language, text, warning):
        window = frame.getContainerWindow()
        box = window.getToolkit().createMessageBox(window, WARNINGBOX if warning else INFOBOX, 1, texts.say(language, "title"), text)
        box.execute()
        box.dispose()

    def getImplementationName(self):
        return COMMANDS

    def supportsService(self, name):
        return name == COMMANDS

    def getSupportedServiceNames(self):
        return (COMMANDS,)


g_ImplementationHelper = unohelper.ImplementationHelper()
g_ImplementationHelper.addImplementation(Functions, FUNCTIONS, ("com.sun.star.sheet.AddIn", FUNCTIONS))
g_ImplementationHelper.addImplementation(Commands, COMMANDS, (COMMANDS,))
