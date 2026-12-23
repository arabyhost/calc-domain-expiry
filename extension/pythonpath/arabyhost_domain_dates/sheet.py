"""Reads the selected domains and writes what the registries say beside them."""
import datetime

from com.sun.star.beans import PropertyValue
from com.sun.star.lang import Locale
from com.sun.star.sheet.ConditionOperator import LESS

from . import names, texts

MOST = 1000
COLUMNS = ("expires", "days", "registrar", "notes")
DATE = "YYYY-MM-DD"
STYLES = (("30", "style_30", 0xB3261E), ("60", "style_60", 0x8A5A00))


class Refused(Exception):
    """Nothing was written. The message is for the user."""


class Selection:
    """The visible, filled cells of the first selected column"""

    def __init__(self, document, language):
        self.document, self.language = document, language
        chosen = document.getCurrentSelection()
        if chosen is None or not chosen.supportsService("com.sun.star.sheet.SheetCellRange"):
            raise Refused(texts.say(language, "select"))
        self.sheet = chosen.getSpreadsheet()
        if self.sheet.isProtected():
            raise Refused(texts.say(language, "protected"))
        area = chosen.getRangeAddress()
        self.column = area.StartColumn
        used = self.sheet.createCursor()
        used.gotoEndOfUsedArea(False)
        used = used.getRangeAddress()
        self.last_column, last_row, rows = used.EndColumn, min(area.EndRow, used.EndRow), []
        if area.StartRow <= last_row:
            cells = self.sheet.getCellRangeByPosition(self.column, area.StartRow, self.column, last_row)
            for part in cells.queryVisibleCells().getRangeAddresses():
                values = self.sheet.getCellRangeByPosition(self.column, part.StartRow, self.column, part.EndRow).getDataArray()
                rows += [(part.StartRow + index, str(row[0])) for index, row in enumerate(values) if row[0] != ""]
        # A heading above the domains has no dot in it
        above = self.sheet.getCellByPosition(self.column, 0).getString()
        self.heading_row = 0 if above and rows and rows[0][0] < 2 and "." not in above else None
        if rows and self.heading_row == rows[0][0]:
            rows.pop(0)
        if not rows:
            raise Refused(texts.say(language, "select"))
        if len(rows) > MOST:
            raise Refused(texts.say(language, "too_many") % MOST)
        self.rows = []
        for row, text in rows:
            try:
                self.rows.append((row, names.ascii_name(names.host(text))))
            except names.Wrong:
                self.rows.append((row, None))

    def target(self):
        """The columns of the last time, or the first four with nothing beside the domains"""
        if self.heading_row is not None:
            row = self.sheet.getCellRangeByPosition(self.column, self.heading_row, self.last_column + 4, self.heading_row).getDataArray()[0]
            for start in range(1, len(row) - 3):
                if all(row[start + index] in texts.TEXTS[key] for index, key in enumerate(COLUMNS)):
                    return self.column + start
        rows = [row for row, _ in self.rows] + ([self.heading_row] if self.heading_row is not None else [])
        for column in range(self.column + 1, self.last_column + 2):
            cells = self.sheet.getCellRangeByPosition(column, min(rows), column + 3, max(rows))
            if not cells.queryContentCells(1023).getCount():
                return column
        return self.last_column + 1


def like(source, cells):
    """The new cells take the letters of the column they belong to"""
    for name in ("CharFontName", "CharHeight", "CharFontNameComplex", "CharHeightComplex", "CharWeight", "CharWeightComplex"):
        setattr(cells, name, getattr(source, name))


def style(document, language, key, color):
    styles, name = document.getStyleFamilies().getByName("CellStyles"), texts.say(language, key)
    if not styles.hasByName(name):
        made = document.createInstance("com.sun.star.style.CellStyle")
        styles.insertByName(name, made)
        made.CharColor, made.CharWeight = color, 150.0
    return name


def warn(document, language, cells):
    """The days turn red under 30 and amber under 60, and stay right as time passes"""
    entries = cells.ConditionalFormat
    entries.clear()
    for limit, key, color in STYLES:
        entries.addNew((PropertyValue("Operator", 0, LESS, 0), PropertyValue("Formula1", 0, limit, 0),
                        PropertyValue("StyleName", 0, style(document, language, key, color), 0)))
    cells.ConditionalFormat = entries


def write(chosen, answers, today=None):
    """Gives how many dates were found, how many domains have none, and how many end within 30 days"""
    document, sheet, language, today = chosen.document, chosen.sheet, chosen.language, today or datetime.date.today()
    first, found, without, soon = chosen.target(), 0, 0, 0
    zero = datetime.date(document.NullDate.Year, document.NullDate.Month, document.NullDate.Day)
    formats, english = document.getNumberFormats(), Locale("en", "US", "")
    dates = formats.queryKey(DATE, english, False)
    dates = formats.addNew(DATE, english) if dates < 0 else dates
    letters = sheet.getColumns().getByIndex(first).getName()
    document.getUndoManager().enterUndoContext(texts.say(language, "title"))
    document.lockControllers()
    try:
        if chosen.heading_row is not None:
            for index, key in enumerate(COLUMNS):
                sheet.getCellByPosition(first + index, chosen.heading_row).setString(texts.say(language, key))
            like(sheet.getCellByPosition(chosen.column, chosen.heading_row),
                 sheet.getCellRangeByPosition(first, chosen.heading_row, first + 3, chosen.heading_row))
        like(sheet.getCellByPosition(chosen.column, chosen.rows[0][0]),
             sheet.getCellRangeByPosition(first, chosen.rows[0][0], first + 3, chosen.rows[-1][0]))
        for row, name in chosen.rows:
            answer = answers.get(name)
            expires, days, registrar, notes = (sheet.getCellByPosition(first + index, row) for index in range(4))
            if answer and answer.expires:
                expires.setValue((answer.expires - zero).days)
                expires.NumberFormat = dates
                days.setFormula("=%s%d-TODAY()" % (letters, row + 1))
                days.NumberFormat = 0
                found += 1
                soon += (answer.expires - today).days < 30
            else:
                expires.setString("")
                days.setString("")
                without += 1
            registrar.setString(answer.registrar if answer else "")
            note = answer.note if answer else "not_a_domain"
            notes.setString(texts.say(language, note) if note else "")
        warn(document, language, sheet.getCellRangeByPosition(first + 1, chosen.rows[0][0], first + 1, chosen.rows[-1][0]))
        for index in range(4):
            sheet.getColumns().getByIndex(first + index).OptimalWidth = True
    finally:
        document.unlockControllers()
        document.getUndoManager().leaveUndoContext()
    return found, without, soon
