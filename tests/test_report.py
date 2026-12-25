"""Tests for the Django report: models, queries and the one page it serves."""

from __future__ import annotations

import datetime as dt
from typing import TYPE_CHECKING

import pytest
from django.core.management import call_command
from django.utils import timezone

from buildings.models import Building
from listings.models import Listing
from notebooks.utils import percentage_change
from sales.models import Sale

if TYPE_CHECKING:
    from django.test import Client

pytestmark = pytest.mark.django_db


@pytest.fixture
def building() -> Building:
    """Load the real building fixture and return Promenade West."""
    call_command("loaddata", "buildings", verbosity=0)
    return Building.objects.get(name="Promenade West")


def make_sale(building: Building, url: str, days_ago: int, price: int) -> Sale:
    """Create one sale for a building a number of days in the past."""
    return Sale.objects.create(
        building=building,
        url=url,
        unit="100",
        square_feet=1000,
        bedrooms=1,
        bathrooms=1,
        date=timezone.now().date() - dt.timedelta(days=days_ago),
        price=price,
    )


def test_fixture_loads(building: Building) -> None:
    """The building fixture loads and includes Promenade West."""
    assert building.region == "Bunker Hill"
    assert Building.objects.count() > 1


def test_sale_windows(building: Building) -> None:
    """Sales fall into the last year or the year before it, never both."""
    make_sale(building, "https://example.com/a", 30, 500000)
    make_sale(building, "https://example.com/b", 500, 400000)
    assert Sale.objects.the_last_year().count() == 1
    assert Sale.objects.the_year_before().count() == 1


def test_median_price(building: Building) -> None:
    """The median price is the middle sale price."""
    for i, price in enumerate([100000, 300000, 200000]):
        make_sale(building, f"https://example.com/{i}", 10 + i, price)
    assert Sale.objects.the_last_year().median_price() == 200000


def test_index_page(client: Client, building: Building) -> None:
    """The home page renders once every window has at least one sale and one listing."""
    for name in ["Promenade West", "Promenade", "Bunker Hill Tower"]:
        place = Building.objects.get(name=name)
        make_sale(place, f"https://example.com/{name}/recent", 30, 500000)
        make_sale(place, f"https://example.com/{name}/older", 500, 400000)
    Listing.objects.create(
        url="https://example.com/listing",
        unit="200",
        square_feet=900,
        bedrooms=1,
        bathrooms=1,
        price=450000,
    )
    response = client.get("/")
    assert response.status_code == 200
    assert b"Promenade West" in response.content


def test_percentage_change() -> None:
    """Percent change is measured against the old value."""
    assert percentage_change(2, 10) == 400.0
    assert percentage_change(0, 10) is None
    with pytest.raises(ZeroDivisionError):
        percentage_change(0, 10, fail_silently=False)


def test_no_missing_migrations() -> None:
    """The models and the migration files agree."""
    call_command("makemigrations", "--check", "--dry-run", verbosity=0)
