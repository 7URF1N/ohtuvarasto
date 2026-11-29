"""Flask-käyttöliittymän toimintatestit."""

# pytest-fixture-parametrin nimi vastaa tarkoituksella fixture-funktiota.
# pylint: disable=redefined-outer-name

import pytest

from app import create_app


@pytest.fixture
def test_client():
    sovellus = create_app()
    sovellus.config["TESTING"] = True
    return sovellus.test_client()


def test_varastoja_voi_luoda_ja_listata(test_client):
    test_client.post(
        "/", data={"toiminto": "luo", "nimi": "Mehu", "tilavuus": "20"}
    )
    test_client.post(
        "/", data={"toiminto": "luo", "nimi": "Olut", "tilavuus": "12.5"}
    )

    vastaus = test_client.get("/")

    assert vastaus.status_code == 200
    assert b"Mehu" in vastaus.data
    assert b"Olut" in vastaus.data
    assert b"20" in vastaus.data
    assert b"12.5" in vastaus.data


def test_tavaraa_voi_lisata_ja_ottaa(test_client):
    test_client.post(
        "/", data={"toiminto": "luo", "nimi": "Mehu", "tilavuus": "10"}
    )

    test_client.post(
        "/", data={"toiminto": "lisaa", "varasto": "0", "maara": "7"}
    )
    lisayksen_jalkeen = test_client.get("/")
    assert b"7</td>" in lisayksen_jalkeen.data

    test_client.post(
        "/", data={"toiminto": "ota", "varasto": "0", "maara": "3"}
    )
    oton_jalkeen = test_client.get("/")
    assert b"4</td>" in oton_jalkeen.data


def test_varastoon_lisays_rajoittuu_vapaaseen_kapasiteettiin(test_client):
    test_client.post(
        "/", data={"toiminto": "luo", "nimi": "Mehu", "tilavuus": "10"}
    )
    test_client.post(
        "/", data={"toiminto": "lisaa", "varasto": "0", "maara": "7"}
    )

    vastaus = test_client.post(
        "/",
        data={"toiminto": "lisaa", "varasto": "0", "maara": "6"},
        follow_redirects=True,
    )

    assert "Varastoon Mehu lisättiin 3." in vastaus.get_data(as_text=True)
    assert (
        b"<td>10</td>\n                            <td>0</td>"
        in vastaus.data
    )


def test_varastosta_otto_rajoittuu_saldoon(test_client):
    test_client.post(
        "/", data={"toiminto": "luo", "nimi": "Mehu", "tilavuus": "10"}
    )
    test_client.post(
        "/", data={"toiminto": "lisaa", "varasto": "0", "maara": "7"}
    )

    vastaus = test_client.post(
        "/",
        data={"toiminto": "ota", "varasto": "0", "maara": "10"},
        follow_redirects=True,
    )

    assert "Varastosta Mehu otettiin 7." in vastaus.get_data(as_text=True)
    assert (
        b"<td>0</td>\n                            <td>10</td>"
        in vastaus.data
    )


@pytest.mark.parametrize(
    "data, virhe",
    [
        (
            {"toiminto": "luo", "nimi": "", "tilavuus": "10"},
            "Anna varastolle nimi.",
        ),
        (
            {"toiminto": "luo", "nimi": "Mehu", "tilavuus": "abc"},
            "pitää olla numero",
        ),
        (
            {"toiminto": "luo", "nimi": "Mehu", "tilavuus": "0"},
            "positiivinen äärellinen luku",
        ),
    ],
)
def test_varaston_luonnin_virheelliset_syotteet(test_client, data, virhe):
    vastaus = test_client.post("/", data=data, follow_redirects=True)

    assert virhe.encode() in vastaus.data
    assert "Varastoja ei ole vielä luotu.".encode() in vastaus.data


def test_tavaran_siirron_virheelliset_syotteet(test_client):
    test_client.post(
        "/", data={"toiminto": "luo", "nimi": "Mehu", "tilavuus": "10"}
    )

    vastaus = test_client.post(
        "/",
        data={"toiminto": "lisaa", "varasto": "42", "maara": "2"},
        follow_redirects=True,
    )
    assert "Valitse olemassa oleva varasto." in vastaus.get_data(as_text=True)

    vastaus = test_client.post(
        "/",
        data={"toiminto": "ota", "varasto": "0", "maara": "-1"},
        follow_redirects=True,
    )
    assert "positiivinen äärellinen luku" in vastaus.get_data(as_text=True)
