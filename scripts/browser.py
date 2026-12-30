"""Scenariusz dla świeżej bazy demonstracyjnej w CI."""

from playwright.sync_api import expect, sync_playwright


def login(page, account):
    page.goto("http://127.0.0.1:8000")
    page.get_by_role("button", name="Zaloguj się").click()
    dialog = page.get_by_role("dialog")
    dialog.get_by_label("Adres e-mail").fill(f"demo{account}@example.org")
    dialog.get_by_label("Hasło").fill("SquadDemo!")
    dialog.get_by_role("button", name="Zaloguj się").click()
    expect(dialog).not_to_be_visible()
    expect(page.locator("button.profile")).to_be_visible()


with sync_playwright() as pw:
    browser = pw.chromium.launch()
    student = browser.new_page(viewport={"width": 390, "height": 844})
    leader = browser.new_page(viewport={"width": 1440, "height": 900})
    login(student, 1)
    student.get_by_label("Szukaj").fill("Notatnik AI")
    expect(student.locator(".card")).to_have_count(1)
    assert student.evaluate("document.documentElement.scrollWidth <= innerWidth")
    student.locator(".card").click()
    student.get_by_role("button", name="Zgłoś się").first.click()
    expect(student.get_by_text("Zgłoszenie · Oczekujące")).to_be_visible()
    login(leader, 2)
    leader.get_by_role("button", name="Moje zespoły").click()
    leader.locator(".card").filter(has_text="Notatnik AI").click()
    leader.get_by_role("button", name="Przyjmij").click()
    expect(leader.get_by_text("Zgłoszenie · Przyjęte")).to_be_visible()
    student.reload()
    student.get_by_role("button", name="Moje zespoły").click()
    student.locator(".card").filter(has_text="Notatnik AI").click()
    student.get_by_label("Wiadomość").fill("Kiedy pierwsze spotkanie?")
    student.get_by_role("button", name="Wyślij").click()
    expect(leader.get_by_role("log")).to_contain_text("Kiedy pierwsze spotkanie?")
    browser.close()
