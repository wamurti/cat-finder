from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List


@dataclass
class RasNamn:
    ras: str
    namn: str
    namn_eng: str
    langhar_korthar: str
    kategori: int
    godkand_fom: str


@dataclass
class Cat:
    namn: str
    ras: str
    farg: str
    ems: str
    kon: str
    fodd: Optional[datetime]
    rasnamn: RasNamn
    rubrik: str
    status: Optional[int]
    statustext: Optional[str]
    longtext: str
    bilder: List[str] = field(default_factory=list)
    pris: Optional[int] = None
    stamnamnformat: str = ""

    # Set from parent annons during parsing
    annons_id: str = ""
    publicerad: Optional[datetime] = None
    uppfodare_fornamn: str = ""
    uppfodare_efternamn: str = ""
    ort: str = ""


def parse_datetime(s: Optional[str]) -> Optional[datetime]:
    if not s:
        return None
    return datetime.strptime(s, "%Y-%m-%d %H:%M:%S")


def parse_cat(data: dict, annons_id: str, publicerad: datetime | None,
              fornamn: str, efternamn: str, ort: str) -> Cat:
    rasnamn_data = data.get("rasnamn", {})
    rasnamn = RasNamn(
        ras=rasnamn_data.get("ras", ""),
        namn=rasnamn_data.get("namn", ""),
        namn_eng=rasnamn_data.get("namn_eng", ""),
        langhar_korthar=rasnamn_data.get("langhar_korthar", ""),
        kategori=rasnamn_data.get("kategori", 0),
        godkand_fom=rasnamn_data.get("godkand_fom", ""),
    )
    return Cat(
        namn=data.get("namn", ""),
        ras=data.get("ras", ""),
        farg=data.get("farg", ""),
        ems=data.get("ems", ""),
        kon=data.get("kon", ""),
        fodd=parse_datetime(data.get("fodd")),
        rasnamn=rasnamn,
        rubrik=data.get("rubrik", ""),
        status=data.get("status"),
        statustext=data.get("statustext"),
        longtext=data.get("longtext", ""),
        bilder=data.get("bilder", []),
        pris=data.get("pris"),
        stamnamnformat=data.get("stamnamnformat", ""),
        annons_id=annons_id,
        publicerad=publicerad,
        uppfodare_fornamn=fornamn,
        uppfodare_efternamn=efternamn,
        ort=ort,
    )


def parse_annonser(response_data: dict) -> list[Cat]:
    """Parse API response and return flat list of all cats with annons metadata attached."""
    cats = []
    annonser = response_data.get("Data", {}).get("annonser", [])
    for annons in annonser:
        annons_id = annons.get("annons_id", "")
        publicerad = parse_datetime(annons.get("publicerad"))
        fornamn = annons.get("fornamn", "")
        efternamn = annons.get("efternamn", "")
        ort = annons.get("ort", "")
        for cat_data in (annons.get("katter") or []):
            cat = parse_cat(cat_data, annons_id, publicerad, fornamn, efternamn, ort)
            cats.append(cat)
    return cats
