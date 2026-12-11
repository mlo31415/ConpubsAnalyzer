from __future__ import annotations
from typing import List
import html

from ConSeries import ConSeriesPage
from FTP import FTP
from ConpubsCounts import ConpubsCounts, NameLinkCounts

from HelpersPackage import ExtractInvisibleTextInsideFanacComment, FindBracketedText2, FindLinkInString
from Log import LogOpen, Log


def main():
    LogOpen("Log -- ConpubsAnalyzer.txt", "Log (Errors) -- ConpubsAnalyzer.txt")

    f=FTP()
    if not f.OpenConnection("FTP Credentials.json"):
        Log("Main: OpenConnection('FTP Credentials.json' failed")
        exit(0)

    Log("Loading root/index.html")
    file=FTP().GetFileAsString("", "index.html")
    if file is None:
        assert False

    # The main page is in V2 (or later) format
    version=ExtractInvisibleTextInsideFanacComment(file, "version")
    if version == "":
        version="2.0"

    listOfConSeries=DownloadMainConlist()
    #listOfConSeries=[x for x in listOfConSeries if "Worldcon" in x.name]#  or "Khan" in x .name]

    FTP().LoggingOff()

    # Walk the list of ConSeries, loading each in turn
    cpc=ConpubsCounts()
    csplist: List[ConpubsCounts]=[]
    for csnl in listOfConSeries:
        csp=ConSeriesPage(csnl.name)
        counts=csp.Counts
        counts.title=csnl.name
        csplist.append(counts)
        cpc+=counts

    Log("\n\n")
    for csp in csplist:
        Log(f"{csp}")

    Log("\nGrand Total: "+cpc.Debug(), isError=True)

    # Write just the grand-total line (the totals for the various kinds of document in conpubs) to its own file
    with open("Conpubs Statistics.txt", "w", encoding="utf-8") as statsfile:
        statsfile.write("Grand Total: "+cpc.Debug()+"\n")


###############################################################################


# (Heavily) modified version of function of same name from ConEditor
def DownloadMainConlist() -> list[NameLinkCounts]:

    Log("Loading root/index.html")
    file=FTP().GetFileAsString("", "index.html")
    if file is None:
        return []

    table, _=FindBracketedText2(file, "fanac-table", caseInsensitive=True)

    # Read every convention link inside the table, in document order. This is independent of the layout
    # (old single-column <table>, current multi-column list, any number of columns or dividers): dividers
    # have no <a> and are naturally skipped.
    listOfConSeries=[]
    rest=table
    while True:
        a, rest=FindBracketedText2(rest, "a", caseInsensitive=True, includeBrackets=True)
        if a == "":
            break
        _, link, text, _=FindLinkInString(a)
        if link == "":
            continue
        if text.strip().lower().startswith(("xxx", "yyy", "zzz")):
            continue    # Skip test con series (ConEditor hides these on the page)
        # ConEditor HTML-escapes the name and href on write (e.g. '&'->'&amp;'), so undo that here
        listOfConSeries.append(NameLinkCounts(Name=html.unescape(text.strip()), URL=html.unescape(link)))

    return listOfConSeries


#############################################
if __name__ == "__main__":
    main()
