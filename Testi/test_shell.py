import re
from playwright.sync_api import expect

from helpers import TAB_DEFINITIONS, switch_main_tab, set_input_value


def test_shell_header_and_theme_toggle(app_page):
    """Verify shell header pills and dark/light theme toggle."""
    expect(app_page.locator(".brand-title")).to_contain_text("PETRIČ")
    expect(app_page.locator(".status-pill")).to_contain_text("SISTEM PRIPRAVLJEN")
    expect(app_page.locator("#last-update-date")).to_be_visible()

    body = app_page.locator("body")
    expect(body).not_to_have_class(re.compile(r"\blight-mode\b"))

    theme_btn = app_page.locator("button.pill-btn", has_text="Temni Način")
    theme_btn.click()
    expect(body).to_have_class(re.compile(r"\blight-mode\b"))

    # Second click returns to dark mode and updates label to 'Svetli Način'
    app_page.locator("#themeText").click()
    expect(body).not_to_have_class(re.compile(r"\blight-mode\b"))
    expect(app_page.locator("#themeText")).to_have_text("Svetli Način")


def test_switch_all_12_tabs_no_errors(app_page):
    """Click every single tab in PETRIČ.KALKULACIJE2.html and verify its iframe renders."""
    tabs = app_page.locator("#tabsNavbar .tab-item")
    expect(tabs).to_have_count(12)

    for tab_key, _label, _iframe_sel, ready_sel in TAB_DEFINITIONS:
        frame = switch_main_tab(app_page, tab_key)
        expect(frame.locator(ready_sel)).to_be_attached()

    assert not app_page._test_errors


def test_nov_izracun_clears_basket_and_resets_active_tab(app_page):
    """Click NOV IZRAČUN, accept confirmation dialog, and verify active calculator resets."""
    pola = switch_main_tab(app_page, "pola")
    set_input_value(pola, "#calc-project-name", "Testni projekt za reset")
    set_input_value(pola, "#width", "210")
    set_input_value(pola, "#height", "297")
    set_input_value(pola, "#quantity", "1000")

    # Add to basket first
    pola.locator('.sticky-footer button[onclick*="addToBasket"]').last.click()
    expect(pola.locator("#basket-items-list")).to_contain_text("Testni projekt za reset")

    # Handle confirm dialog on NOV IZRAČUN
    dialogs = []
    app_page.on("dialog", lambda d: (dialogs.append(d.message), d.accept()))
    app_page.locator("button.pill-btn", has_text="NOV IZRAČUN").click()

    assert len(dialogs) == 1
    assert "NOV IZRAČUN" in dialogs[0]

    # After reload of active iframe, project name and basket are cleared
    pola.locator("#quantity").wait_for(state="attached", timeout=15000)
    expect(pola.locator("#calc-project-name")).to_have_value("")
    expect(pola.locator("#basket-container")).to_be_hidden()
