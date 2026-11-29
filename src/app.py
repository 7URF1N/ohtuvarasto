"""Web-käyttöliittymä Ohtuvaraston varastojen hallintaan."""

from math import isfinite

from flask import (
    Flask,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from varasto import Varasto


def create_app():
    """Luo sovelluksen ja sille oman muistissa säilyvän varastolistan."""
    sovellus = Flask(__name__)
    sovellus.config["SECRET_KEY"] = "ohtuvarasto-local"
    sovellus.config["VARASTOT"] = []
    sovellus.add_url_rule("/", "index", index, methods=["GET"])
    sovellus.add_url_rule(
        "/", "kasittele_lomake", kasittele_lomake, methods=["POST"]
    )
    return sovellus


def index():
    """Näytä varastot ja niiden saldot."""
    return render_template(
        "index.html", varastot=current_app.config["VARASTOT"]
    )


def kasittele_lomake():
    """Käsittele uuden varaston tai varastosiirron lomake."""
    toiminto = request.form.get("toiminto")
    if toiminto == "luo":
        _luo_varasto()
    elif toiminto in ("lisaa", "ota"):
        _kasittele_tavara(toiminto)
    else:
        flash("Tuntematon toiminto.", "virhe")
    return redirect(url_for("index"))


def _lue_positiivinen_luku(arvo, kentta):
    if not arvo:
        flash(f"Anna {kentta}.", "virhe")
        return None
    try:
        luku = float(arvo)
    except ValueError:
        flash(f"{kentta.capitalize()} pitää olla numero.", "virhe")
        return None
    if not isfinite(luku) or luku <= 0:
        flash(
            f"{kentta.capitalize()} pitää olla positiivinen äärellinen luku.",
            "virhe",
        )
        return None
    return luku


def _luo_varasto():
    nimi = request.form.get("nimi", "").strip()
    if not nimi:
        flash("Anna varastolle nimi.", "virhe")
        return
    tilavuus = _lue_positiivinen_luku(request.form.get("tilavuus"), "tilavuus")
    if tilavuus is None:
        return
    kohde = {"nimi": nimi, "varasto": Varasto(tilavuus)}
    current_app.config["VARASTOT"].append(kohde)
    flash(f"Varasto {nimi} luotiin.", "onnistui")


def _kasittele_tavara(toiminto):
    kohde = _valitse_varasto()
    if kohde is None:
        return
    maara = _lue_positiivinen_luku(request.form.get("maara"), "määrä")
    if maara is None:
        return
    if toiminto == "lisaa":
        _lisaa_tavaraa(kohde, maara)
        return
    _ota_tavaraa(kohde, maara)


def _valitse_varasto():
    try:
        indeksi = int(request.form.get("varasto", ""))
        if indeksi < 0:
            raise IndexError
        return current_app.config["VARASTOT"][indeksi]
    except (ValueError, IndexError):
        flash("Valitse olemassa oleva varasto.", "virhe")
        return None


def _lisaa_tavaraa(kohde, maara):
    varasto = kohde["varasto"]
    vanha_saldo = varasto.saldo
    varasto.lisaa_varastoon(maara)
    lisatty = varasto.saldo - vanha_saldo
    flash(f"Varastoon {kohde['nimi']} lisättiin {lisatty:g}.", "onnistui")


def _ota_tavaraa(kohde, maara):
    otettu = kohde["varasto"].ota_varastosta(maara)
    flash(f"Varastosta {kohde['nimi']} otettiin {otettu:g}.", "onnistui")


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
