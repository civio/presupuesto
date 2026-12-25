import pytest

pytestmark = pytest.mark.django_db


def test_ignores_accents(client):
    # The unaccent_spa search configuration matches 'TRACCIÓ' when searching 'traccio'
    response = client.get('/ca/busqueda', {'q': 'traccio', 'year': '2025'})
    assert response.status_code == 200
    assert 'TRACCIÓ' in response.content.decode()


def test_finds_glossary_terms(client):
    response = client.get('/es/busqueda', {'q': 'clasificacion'})
    assert 'Clasificación orgánica del presupuesto de gasto' in response.content.decode()


@pytest.mark.parametrize('year', ['all', '2024', 'nonsense', "2025'; --"])
def test_any_year_parameter_works(client, year):
    # Invalid years fall back to the latest one instead of failing. See civio/presupuesto-management#1404
    assert client.get('/es/busqueda', {'q': 'impuesto', 'year': year}).status_code == 200


def test_lists_the_years_to_search_in(client):
    content = client.get('/es/busqueda', {'q': 'impuesto'}).content.decode()
    assert '2024' in content and '2025' in content


def test_lists_matching_expense_and_income_articles(client):
    expense = client.get('/es/busqueda', {'q': 'Personal funcionario'}).content.decode()
    assert '<a href="/es/articulos/g/12/personal-funcionario">Personal funcionario</a>' in expense

    income = client.get('/es/busqueda', {'q': 'Impuestos sobre el capital'}).content.decode()
    assert '<a href="/es/articulos/i/11/impuestos-sobre-el-capital">Impuestos sobre el capital</a>' in income


def test_slugifies_heading_article_links(client):
    income = client.get('/es/busqueda', {'q': 'actividades economicas'}).content.decode()
    url = '/es/articulos/i/13/impuesto-sobre-las-actividades-economicas'
    assert '<a href="%s">Impuesto sobre las actividades económicas</a>' % url in income
    assert '<a href="%s">Impuesto sobre actividades económicas</a>' % url in income
    assert 'Impuesto%20sobre%20las%20actividades' not in income

    expense = client.get('/es/busqueda', {'q': 'Retribuciones basicas'}).content.decode()
    url = '/es/articulos/g/12/personal-funcionario'
    assert '<a href="%s">Personal funcionario</a>' % url in expense
    assert '<a href="%s">Retribuciones básicas</a>' % url in expense
    assert 'Personal%20funcionario' not in expense
