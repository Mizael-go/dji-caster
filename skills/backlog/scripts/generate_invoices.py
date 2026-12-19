#!/usr/bin/env python3
"""Generate 3 French invoices for Imag'in project — 30/40/30 split."""

from datetime import date
from pathlib import Path

from weasyprint import HTML

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "invoices"

SELLER_NAME = "Hantsaniala Eléo"
SELLER_ADDR = "Lot 50 II Bis Tanjondava\nTalatamaty Ambohidratrimo 105"
SELLER_INFO = f"{SELLER_NAME}\n{SELLER_ADDR}"

CLIENT_NAME = "Yannick Grillon-Mixtur"
CLIENT_COMPANY = ".COM AGENCE CONNECT OUTREMER"
CLIENT_ADDR = "BELCOURT, 156 RUE DES HORTENSIAS\n97122 BAIE-MAHAULT"
CLIENT_INFO = f"{CLIENT_NAME}\n{CLIENT_COMPANY}\n{CLIENT_ADDR}"

TOTAL_HT = 6000.00

INVOICES = [
    {
        "num": "FACT-001",
        "percent": 0.30,
        "label": "JALON 1 — Infrastructure, donnees et gestion des ecoles",
        "desc": (
            "Lot 1 : Infrastructure & Configuration du projet\n"
            "  - Docker + Nginx + PostgreSQL (docker-compose)\n"
            "  - Initialisation Django (apps, DRF, CORS)\n"
            "  - Initialisation Vue 3 + Vite + Router + Pinia\n"
            "  - Theme global charte Imag'in (#111111, #CC1A1A)\n\n"
            "Lot 2 : Modeles de donnees\n"
            "  - 8 modeles : School, Formula, PriceHistory, Order, OrderItem,\n"
            "    Sibling, AdminUser, DeliveryNoteNumber\n"
            "  - Migrations et seed des 7 formules\n\n"
            "Lot 3 : Authentification administrateur\n"
            "  - Login JWT (access + refresh)\n"
            "  - Middleware auth DRF (IsAuthenticated)\n"
            "  - Page de connexion et route guards Vue Router\n\n"
            "Lot 4 : Gestion des ecoles (admin)\n"
            "  - CRUD ecoles, liste avec recherche\n"
            "  - Toggle ouverture/fermeture des commandes\n"
            "  - Generation QR code PNG et lien unique\n"
            "  - Copie du lien en un clic"
        ),
    },
    {
        "num": "FACT-002",
        "percent": 0.40,
        "label": "JALON 2 — Parcours parent et gestion des commandes",
        "desc": (
            "Lot 5 : Parcours de commande parent (6 etapes)\n"
            "  - Etape 1 : Acces QR code/lien ou selection manuelle\n"
            "  - Etape 2 : Formulaire eleve (prenom, nom, classe)\n"
            "  - Etape 3 : 7 cartes formules avec selection, quantites +/-, total temps reel,\n"
            "    champ fratrie conditionnel\n"
            "  - Etape 4 : Recapitulatif avec boutons Modifier / Payer\n"
            "  - Etape 5 : Paiement Stripe (carte, Apple Pay, Google Pay, 3D Secure)\n"
            "  - Etape 6 : Confirmation avec numero de commande IMG-XXXXXX\n"
            "  - Store Pinia pour gestion d'etat du parcours\n"
            "  - Validation frontend + backend\n"
            "  - Gestion des erreurs et echecs de paiement\n\n"
            "Lot 6 : Tableau de bord administrateur\n"
            "  - KPIs : commandes, CA, ecoles, attentes\n"
            "  - Alerte commandes en attente > 48h\n"
            "  - Liste des 10 dernieres commandes\n\n"
            "Lot 7 : Gestion des commandes (admin)\n"
            "  - Liste complete avec filtres (ecole, classe, statut, periode)\n"
            "  - Recherche par nom d'eleve\n"
            "  - Tri par date, montant, ecole\n"
            "  - Detail commande et marquage Remis\n"
            "  - Saisie manuelle d'une commande"
        ),
    },
    {
        "num": "FACT-003",
        "percent": 0.30,
        "label": "JALON 3 — Finalisation, exports et mise en production",
        "desc": (
            "Lot 8 : Gestion des tarifs (admin)\n"
            "  - Modification des prix avec historique\n"
            "  - Nouveau prix applique uniquement aux nouvelles commandes\n\n"
            "Lot 9 : Export CSV\n"
            "  - Format exact Imag'in (colonnes, ordre, en-tete)\n"
            "  - Compatible Excel (UTF-8 BOM, separateur point-virgule)\n\n"
            "Lot 10 : Bon de livraison PDF\n"
            "  - Logo Imag'in, en-tete, coordonnees ecole\n"
            "  - Tableau recapitulatif par classe avec totaux\n"
            "  - Numerotation continue et permanente\n\n"
            "Lot 11 : Communications automatiques\n"
            "  - Email confirmation parent (template charte Imag'in)\n"
            "  - Notification photographe (imagin97160@gmail.com)\n"
            "  - Facture Stripe automatique\n\n"
            "Lot 12 : Tests et qualite\n"
            "  - Tests unitaires modeles et API (pytest-django)\n"
            "  - Tests webhook Stripe (mocking)\n"
            "  - Tests composants Vue (Vitest)\n"
            "  - Tests E2E parcours parent complet (Playwright)\n"
            "  - Validation mobile (iPhone SE, Samsung Galaxy A)\n\n"
            "Lot 13 : Deploiement et mise en production\n"
            "  - Configuration Nginx (reverse proxy, SSL)\n"
            "  - Script de deploiement Docker\n"
            "  - Domaine, certificat Let's Encrypt\n"
            "  - Sauvegarde automatique base de donnees"
        ),
    },
]

CSS = """
    @page {
        size: A4;
        margin: 20mm 15mm;
    }
    body {
        font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
        font-size: 11pt;
        line-height: 1.5;
        color: #333;
    }
    .header {
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        margin-bottom: 40px;
    }
    .header .title {
        font-size: 28pt;
        font-weight: bold;
        color: #111;
    }
    .header .title .accent {
        color: #ffd200;
    }
    .header .seller {
        text-align: right;
        font-size: 10pt;
        color: #555;
    }
    .info-table {
        width: 100%;
        margin-bottom: 35px;
        border-collapse: collapse;
    }
    .info-table td {
        vertical-align: top;
        padding: 10px 15px;
        width: 50%;
    }
    .info-table .box {
        border: 1px solid #ddd;
        border-radius: 4px;
        padding: 12px 15px;
        min-height: 70px;
    }
    .info-table .box strong {
        display: block;
        margin-bottom: 4px;
        font-size: 10pt;
        color: #777;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    .info-table .box .content {
        font-size: 10pt;
        line-height: 1.6;
        white-space: pre-line;
    }
    .details {
        margin-bottom: 10px;
        font-size: 10pt;
        color: #555;
    }
    .details td {
        padding: 2px 0;
    }
    .details td:last-child {
        text-align: right;
    }
    table.items {
        width: 100%;
        border-collapse: collapse;
        margin: 15px 0 30px;
    }
    table.items th {
        background: #111;
        color: #fff;
        padding: 10px 12px;
        text-align: left;
        font-weight: 600;
        font-size: 10pt;
    }
    table.items th.right {
        text-align: right;
    }
    table.items td {
        padding: 10px 12px;
        border-bottom: 1px solid #eee;
        vertical-align: top;
        font-size: 10pt;
    }
    table.items td.right {
        text-align: right;
    }
    table.items td.desc {
        white-space: pre-line;
        font-size: 9pt;
        color: #555;
        line-height: 1.5;
    }
    .totals {
        width: 100%;
        margin-bottom: 40px;
    }
    .totals td {
        padding: 6px 12px;
        font-size: 11pt;
    }
    .totals td:last-child {
        text-align: right;
        width: 150px;
    }
    .totals .grand-total td {
        font-size: 14pt;
        font-weight: bold;
        color: #111;
        border-top: 3px solid #ffd200;
        padding-top: 10px;
    }
    .footer {
        margin-top: 50px;
        padding-top: 15px;
        border-top: 2px solid #ffd200;
        font-size: 9pt;
        color: #777;
        line-height: 1.6;
    }
    .footer strong {
        color: #333;
    }
"""


def fmt(n):
    return f"{n:,.2f} €".replace(",", " ")


def generate(num, percent, label, desc):
    amount = TOTAL_HT * percent
    today = date.today().strftime("%d/%m/%Y")

    html = f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<title>Facture {num}</title>
<style>{CSS}</style>
</head>
<body>

<div class="header">
    <div class="title">
        FACTURE<br>
        <span class="accent">___</span>
    </div>
    <div class="seller">
        <strong>{SELLER_NAME}</strong><br>
        {SELLER_ADDR}
    </div>
</div>

<table class="info-table">
    <tr>
        <td>
            <div class="box">
                <strong>Destinataire</strong>
                <div class="content">{CLIENT_INFO}</div>
            </div>
        </td>
        <td>
            <div class="box">
                <strong>Facture</strong>
                <div class="content">
N° : {num}
Date d'emission : {today}
Echeance : reception
                </div>
            </div>
        </td>
    </tr>
</table>

<h2 style="font-size:14pt; color:#111; margin-bottom:8px;">{label}</h2>

<table class="items">
    <thead>
        <tr>
            <th style="width:50%;">Description</th>
            <th style="width:60px;" class="right">Qté</th>
            <th style="width:100px;" class="right">Prix unitaire</th>
            <th style="width:110px;" class="right">Total</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td class="desc">{desc}</td>
            <td class="right">1</td>
            <td class="right">{fmt(amount)}</td>
            <td class="right"><strong>{fmt(amount)}</strong></td>
        </tr>
    </tbody>
</table>

<table class="totals">
    <tr>
        <td>Total HT</td>
        <td>{fmt(amount)}</td>
    </tr>
    <tr>
        <td>TVA (non applicable)</td>
        <td>0,00 €</td>
    </tr>
    <tr class="grand-total">
        <td>Total TTC</td>
        <td>{fmt(amount)}</td>
    </tr>
</table>

<div class="footer">
    <strong>Modalites de paiement :</strong> Western Union<br>
    <strong>Emetteur :</strong> {SELLER_NAME}<br><br>
    <em>Paiement a reception de facture.</em><br><br>
    <span style="font-size:8pt; color:#aaa;">
        {SELLER_NAME} — {SELLER_ADDR.replace(chr(10), ', ')}<br>
        TVA non applicable — Prestation de service hors France
    </span>
</div>

</body>
</html>"""
    return html


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    for inv in INVOICES:
        num = inv["num"]
        percent = inv["percent"]
        label = inv["label"]
        desc = inv["desc"]
        amount = TOTAL_HT * percent

        html = generate(num, percent, label, desc)
        output = OUTPUT_DIR / f"{num}.pdf"

        print(f"Generation de {num}... {percent*100:.0f}% = {fmt(amount)}")
        HTML(string=html).write_pdf(str(output))
        print(f"  -> {output}")

    print("\nTermine. 3 factures generees.")


if __name__ == "__main__":
    main()
