import re
from playwright.sync_api import expect

from helpers import switch_main_tab


def test_zaloga_navigation_and_stock_search(app_page):
    """ZALOGA: navigate all pages, search stock table, clear filters."""
    zaloga = switch_main_tab(app_page, "zaloga")

    for page_name in ["receipt", "issue", "stock", "history", "inventory", "yeartransfer", "backup", "home"]:
        nav_btn = zaloga.locator(f'nav button[data-page="{page_name}"]')
        nav_btn.click()
        expect(nav_btn).to_have_class(re.compile(r"\bactive\b"))
        expect(zaloga.locator(f"section#{page_name}")).to_have_class(re.compile(r"\bactive\b"))

    # Go to Trenutna zaloga and verify table renders + search filters rows
    zaloga.locator('nav button[data-page="stock"]').click()
    rows = zaloga.locator("#stockBody tr")
    total_rows = rows.count()
    assert total_rows > 0

    zaloga.locator("#stockSearch").fill("ZZZZ_NON_EXISTENT_MATERIAL_999")
    zaloga.locator("#stockSearch").dispatch_event("input")
    filtered_rows = zaloga.locator("#stockBody tr").count()
    assert filtered_rows < total_rows

    zaloga.locator("#clearStockFilters").click()
    assert zaloga.locator("#stockBody tr").count() == total_rows


def test_zaloga_forms_clear_and_admin_modal(app_page):
    """ZALOGA: test receipt/issue clear buttons and NOV MATERIAL login modal."""
    zaloga = switch_main_tab(app_page, "zaloga")

    # Receipt form fill + clear
    zaloga.locator('nav button[data-page="receipt"]').click()
    zaloga.locator("#rQty").fill("250")
    zaloga.locator("#rDoc").fill("TEST-DOC-1")
    zaloga.locator("#clearReceipt").click()
    expect(zaloga.locator("#rQty")).to_have_value("")

    # Issue form fill + clear
    zaloga.locator('nav button[data-page="issue"]').click()
    zaloga.locator("#iQty").fill("50")
    zaloga.locator("#iDoc").fill("DN-999")
    zaloga.locator("#clearIssue").click()
    expect(zaloga.locator("#iQty")).to_have_value("")

    # NOV MATERIAL modal opens and closes cleanly
    zaloga.locator("#adminMaterialBtn").click()
    expect(zaloga.locator("#adminOverlay")).to_be_visible()
    zaloga.locator("#adminCloseBtn").click()
    expect(zaloga.locator("#adminOverlay")).to_be_hidden()
