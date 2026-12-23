# Domain Expiry Dates

An extension for LibreOffice Calc. It writes beside each domain in your sheet when it expires, how many days are left and where it is registered.

![A sheet of domains with their dates](docs/dates-en.png)

Made by [ArabyHost](https://arabyhost.com/en/), a web host and [domain seller](https://arabyhost.com/en/domains/) in Cairo. The extension works with domains bought anywhere and needs no account.

## Install

Download `domain-expiry-dates.oxt` from the [latest release](https://github.com/arabyhost/calc-domain-expiry/releases/latest) and open it: LibreOffice asks and installs it. Then restart LibreOffice. It needs version 7.0 or later, on Windows, macOS or Linux. On Debian and Ubuntu, install the package `python3-uno` too.

## Look up the dates

1. Select the cells that hold the domains, or the whole column. Addresses of pages and email addresses work as well.
2. Choose **Tools ▸ Add-Ons ▸ Domains ▸ Look up expiry dates**.

Four columns appear: the date, the days left, the registrar and a note. The days are a formula, so they count down by themselves, red under 30 days and amber under 60. Choose the command again after you renew: with a heading above the domains, it writes in the same columns. Undo takes everything back in one step.

The note tells you what a date alone does not: that a domain was stopped, that it has ended and can still be saved, or that it does not exist. What to do then is in our guide to [watching expiry dates](https://arabyhost.com/en/guides/domain-expiry-monitoring/).

## Functions

| Function | Gives |
| --- | --- |
| `=DOMAINNAME("https://www.example.com/page")` | `example.com` |
| `=DOMAINASCII("مثال.com")` | `xn--mgbh0fb.com` |
| `=DOMAINUNICODE("xn--mgbh0fb.com")` | `مثال.com` |

## Where the dates come from

From the registry of each ending, over RDAP, the public service that replaced WHOIS. Your computer asks the registry directly; only the names of the domains leave it, and only when you choose the command. It asks two questions at a time of one registry, and waits when a registry asks it to.

Some registries publish no date: `.de`, `.eu`, `.ch`, and most Arab country endings such as `.eg` and `.sa`. The note says so, and the date is in the account where the domain was bought.

## From a macro

```python
menu = ctx.ServiceManager.createInstanceWithContext("com.arabyhost.calc.DomainDatesMenu", ctx)
menu.trigger("dates:quiet")   # the selected cells, without the window at the end
```

## العربية

إضافة لبرنامج LibreOffice Calc تكتب بجوار كل دومين في ورقتك تاريخ انتهائه وعدد الأيام الباقية والشركة المسجل لديها. حدد الدومينات، ثم اختر **أدوات ◂ وظائف إضافية ◂ الدومينات ◂ معرفة تواريخ الانتهاء**. تأتي التواريخ من سجل كل امتداد مباشرة، وتعمل الإضافة مع الدومينات المشتراة من أي مكان دون حساب. بعض السجلات لا تنشر التاريخ، مثل ‎.eg و‎.sa.

![تواريخ انتهاء الدومينات في جدول عربي](docs/dates-ar.png)

## Français

Une extension pour LibreOffice Calc qui écrit à côté de chaque domaine sa date d'expiration, les jours restants et son bureau d'enregistrement. Sélectionnez les domaines, puis **Outils ▸ Add-ons ▸ Domaines ▸ Chercher les dates d'expiration**. Les dates viennent du registre de chaque extension.

## Build and test

```sh
python3 tools/build.py                               # needs libreoffice-dev
python3 -m unittest discover tests                   # the names, and a pretend registry
python3 tests/office.py dist/domain-expiry-dates.oxt # inside a real LibreOffice
```

This extension was written with the help of an AI assistant and tested in LibreOffice on Linux and Windows. MIT licence.
