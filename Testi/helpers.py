import re
from playwright.sync_api import Page, FrameLocator, expect

TAB_DEFINITIONS = [
    ("pola", "POLA", "#iframe_pola", "#quantity"),
    ("blok", "BLOK", "#iframe_blok", "#quantity"),
    ("brosura", "BROŠURA", "#iframe_brosura", "#quantity"),
    ("tenovis", "TENOVIS", "#iframe_tenovis", "#quantity"),
    ("krka", "KRKA", "#iframe_krka", "#krka-quantity"),
    ("kuverte", "KUVERTE", "#iframe_kuverte", "#calc-quantities"),
    ("etikete", "ETIKETE", "#iframe_etikete", "#quantity"),
    ("koledar", "KOLEDARJI", "#iframe_koledar", "#proj-quantities"),
    ("zaloga", "ZALOGA", "#iframe_zaloga", "#stockSearch"),
    ("sorte", "SORTE NA POLO", "#iframe_sorte", "#slots-count"),
    ("pakiranje", "ŠKATLE & PALETE", "#iframe_pakiranje", "#inp-quantity"),
    ("voda", "VODA DN", "#iframe_voda", "#dnNumber"),
]


def switch_main_tab(page: Page, tab_key: str) -> FrameLocator:
    """Click a top tab in PETRIČ.KALKULACIJE2.html and return its FrameLocator."""
    tab_map = {k: (label, iframe_sel, ready_sel) for k, label, iframe_sel, ready_sel in TAB_DEFINITIONS}
    label, iframe_sel, ready_sel = tab_map[tab_key]
    tab_btn = page.locator("#tabsNavbar .tab-item", has_text=label).first
    tab_btn.click()
    expect(tab_btn).to_have_class(re.compile(r"\bactive\b"))
    iframe_el = page.locator(iframe_sel)
    expect(iframe_el).to_have_class(re.compile(r"\bactive\b"))
    frame = page.frame_locator(iframe_sel)
    frame.locator(ready_sel).wait_for(state="attached", timeout=15000)
    return frame


def parse_euro(text: str) -> float:
    """Parse Slovenian/European formatted number or Euro price like '1.234,56 €' -> 1234.56."""
    raw = text or ""
    euro_match = re.search(r"([-+]?[\d.]+,\d+|[-+]?\d+(?:\.\d+)?)\s*€", raw)
    if euro_match:
        cleaned = euro_match.group(1)
    else:
        num_match = re.search(r"[-+]?[\d.]+,\d+|[-+]?\d+(?:\.\d+)?", raw)
        if not num_match:
            return 0.0
        cleaned = num_match.group(0)
    if "," in cleaned and "." in cleaned:
        cleaned = cleaned.replace(".", "").replace(",", ".")
    elif "," in cleaned:
        cleaned = cleaned.replace(",", ".")
    return float(cleaned)


def set_input_value(frame: FrameLocator, selector: str, value: str):
    """Click, fill, and dispatch input/change events on a field inside an iframe."""
    loc = frame.locator(selector)
    loc.scroll_into_view_if_needed()
    loc.click()
    loc.fill(str(value))
    loc.dispatch_event("input")
    loc.dispatch_event("change")
    loc.press("Tab")


def select_dropdown(frame: FrameLocator, selector: str, value: str):
    """Scroll to, select option by value, and trigger change on a <select>."""
    loc = frame.locator(selector)
    loc.scroll_into_view_if_needed()
    loc.select_option(str(value))
    loc.dispatch_event("change")


def set_checkbox(frame: FrameLocator, selector: str, checked: bool):
    """Toggle a checkbox to the requested state using real click if needed."""
    loc = frame.locator(selector)
    loc.scroll_into_view_if_needed()
    if loc.is_checked() != checked:
        loc.click()


def click_calc_tab(frame: FrameLocator, btn_id: str):
    """Click a calculator sub-tab button like '#btn-calc-tab-vse'."""
    btn = frame.locator(f"#{btn_id}")
    btn.scroll_into_view_if_needed()
    btn.click()
