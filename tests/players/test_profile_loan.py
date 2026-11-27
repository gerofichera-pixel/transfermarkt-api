"""Préstamos (2026-11-27): el perfil debe distinguir 'Contract expires' (fin del préstamo) del contrato con el club dueño.
Prueba OFFLINE con HTML guardado (no consulta a Transfermarkt). profile_on_loan_unknown_parent_contract.html es el cuadro real de
Clever Ferreira (Atl. Tucumán, a préstamo de Sportivo Ameliano); los otros dos son variantes sintéticas del mismo HTML."""
import os

from lxml import html

from app.schemas.players.profile import PlayerClub
from app.services.players.profile import TransfermarktPlayerProfile

FIX = os.path.join(os.path.dirname(os.path.dirname(__file__)), "fixtures")


def club_of(name):
    svc = TransfermarktPlayerProfile.__new__(TransfermarktPlayerProfile)
    svc.response = {}
    svc.page = html.fromstring(open(os.path.join(FIX, name), encoding="utf-8").read())
    svc.response["id"] = "1"
    # solo la parte del club (el resto del perfil no cambió)
    from app.utils.utils import extract_from_url
    from app.utils.xpath import Players
    P = Players.Profile
    loan = svc.get_text_by_xpath(P.CURRENT_CLUB_LOAN_FROM_NAME)
    return {
        "id": extract_from_url(svc.get_text_by_xpath(P.CURRENT_CLUB_URL)),
        "name": svc.get_text_by_xpath(P.CURRENT_CLUB_NAME),
        "joined": svc.get_text_by_xpath(P.CURRENT_CLUB_JOINED),
        "contractExpires": svc.get_text_by_xpath(P.CURRENT_CLUB_CONTRACT_EXPIRES),
        "contractOption": svc.get_text_by_xpath(P.CURRENT_CLUB_CONTRACT_OPTION),
        "lastClubId": None, "lastClubName": None, "mostGamesFor": None,
        "isOnLoan": loan is not None,
        "loanedFromId": extract_from_url(svc.get_text_by_xpath(P.CURRENT_CLUB_LOAN_FROM_URL)),
        "loanedFromName": loan,
        "contractThereExpires": svc.get_text_by_xpath(P.CURRENT_CLUB_CONTRACT_THERE_EXPIRES),
    }


def test_on_loan_parent_contract_unknown():
    c = PlayerClub(**club_of("profile_on_loan_unknown_parent_contract.html")).model_dump()
    assert c["is_on_loan"] is True and c["loaned_from_name"] == "Sportivo Ameliano" and c["loaned_from_id"] == "95571"
    assert str(c["contract_expires"]) == "2026-12-31"      # fin del préstamo
    assert c["contract_there_expires"] is None             # "-" → sin dato


def test_on_loan_with_parent_contract():
    c = PlayerClub(**club_of("profile_on_loan_with_parent_contract.html")).model_dump()
    assert c["is_on_loan"] is True and str(c["contract_there_expires"]) == "2028-06-30"


def test_not_on_loan():
    c = PlayerClub(**club_of("profile_not_on_loan.html")).model_dump()
    assert c["is_on_loan"] is False and c["loaned_from_name"] is None and c["loaned_from_id"] is None
    assert c["contract_there_expires"] is None and str(c["contract_expires"]) == "2026-12-31"
