"""Browser smoke test: drives index.html in headless Chromium with invented data.

    uv run --with playwright python tests/smoke.py

Set CHROME to a Chromium executable to use that instead of Playwright's own.
"""
import json
import os
import pathlib
import tempfile

from playwright.sync_api import expect, sync_playwright

PAGE = (pathlib.Path(__file__).resolve().parent.parent / "index.html").as_uri()

# The exact shape the first public version saved, so old data must keep working.
OLD_DATA = {
    "pb_profiles": [{"id": "p1", "name": "Demo lifter", "color": "#2E5B73", "unit": "kg", "createdAt": 0}],
    "pb_sessions": [
        {"id": "s1", "profileId": "p1", "date": "2026-12-01", "dayId": "d1", "dayLabel": "Heavy Lower", "status": "completed",
         "exercises": [{"exerciseId": "back-squat", "sets": [{"weight": 100, "reps": 5, "rir": 3.5}]}, {"exerciseId": "rdl", "sets": []}]},
        {"id": "s2", "profileId": "p1", "date": "2026-12-02", "dayId": "d2", "dayLabel": "Heavy Upper", "status": "missed", "exercises": []},
        {"id": "s3", "profileId": "p1", "date": "2026-12-08", "dayId": "d1", "dayLabel": "Heavy Lower", "status": "completed",
         "exercises": [{"exerciseId": "back-squat", "sets": [{"weight": 105, "reps": 5, "rir": 3.5}]}]},
    ],
    "pb_cursors": {"p1": {"dayIndex": 0, "completedCount": 10}},
    "pb_current_profile": "p1",
}


def stored(page, key):
    return page.evaluate("k => JSON.parse(localStorage.getItem(k))", key)


def open_page(browser, data=None, **kwargs):
    context = browser.new_context(viewport={"width": 390, "height": 844}, accept_downloads=True, **kwargs)
    page = context.new_page()
    page.errors = []
    page.on("pageerror", lambda e: page.errors.append(str(e)))
    page.goto(PAGE)
    if data:
        page.evaluate("d => { for (const k in d) localStorage[k] = JSON.stringify(d[k]) }", data)
        page.reload()
    return page


def hold(page, name, ms):
    box = page.get_by_role("button", name=name).bounding_box()
    page.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
    page.mouse.down()
    page.wait_for_timeout(ms)
    page.mouse.up()


def test_session_on_old_data(browser):
    page = open_page(browser, OLD_DATA)
    button = lambda name: page.get_by_role("button", name=name, exact=True)
    expect(page.locator("h1")).to_have_text("Heavy Lower")
    # 105 kg at RIR 3.5 beats the target by 1.5, so the app adds 5 kg
    expect(page.locator(".loadtext")).to_have_text("110 kg. Back Squat: 25 + 20 each side")
    button("Start session").click()
    button("Log set 1 of 4").click()
    button("More weight").click()
    expect(page.locator("#bar .loadtext")).to_have_text("25 + 20 + 2.5 each side")
    button("Log set 2 of 4").click()
    button("Undo set 2").click()

    # The keyboard: typed values redraw the bar, a blank box refuses to log
    page.locator("#weight").fill("101")
    expect(page.locator("#bar .loadtext")).to_have_text("Closest load is 100 kg: 25 + 15 each side")
    page.locator("#weight").fill("")
    button("Log set 2 of 4").click()
    expect(button("Log set 2 of 4")).to_be_visible()
    page.locator("#weight").fill("112,5")
    button("Log set 2 of 4").click()

    page.reload()  # phones drop background tabs between sets
    expect(button("Log set 3 of 4")).to_be_visible()
    button("1").click()
    button("Log set 3 of 4").click()
    button("Log set 4 of 4").click()
    button("Log an extra set").click()
    button("Next: Romanian Deadlift").click()
    expect(page.locator(".lift.open h2")).to_have_text("Romanian Deadlift")
    button("Log set 1 of 3").click()
    button("Finish early").click()

    saved = stored(page, "pb_sessions")[-1]
    assert saved["status"] == "completed" and saved["dayId"] == "d1"
    assert [e["exerciseId"] for e in saved["exercises"]] == ["back-squat", "rdl", "leg-press", "walking-lunge", "calf-raise-1"]
    assert saved["exercises"][0]["sets"] == [
        {"weight": 110, "reps": 4, "rir": 2}, {"weight": 112.5, "reps": 4, "rir": 2},
        {"weight": 112.5, "reps": 4, "rir": 1}, {"weight": 112.5, "reps": 4, "rir": 1}, {"weight": 112.5, "reps": 4, "rir": 1}]
    assert saved["exercises"][1]["sets"] == [{"weight": 20, "reps": 8, "rir": 2}]
    assert stored(page, "pb_cursors")["p1"] == {"dayIndex": 1, "completedCount": 11}
    assert stored(page, "pb_draft") is None
    expect(page.locator("h1")).to_have_text("Heavy Upper")
    assert not page.errors, page.errors


def test_history_and_progress(browser):
    page = open_page(browser, OLD_DATA)
    page.get_by_role("button", name="History", exact=True).click()
    expect(page.locator(".log")).to_have_count(3)
    expect(page.locator(".log .line")).to_contain_text("Missed")
    page.locator(".log summary").first.click()
    expect(page.locator(".log dd").first).to_have_text("105 kg × 5")
    page.get_by_role("button", name="Progress", exact=True).click()
    expect(page.locator(".read strong")).to_have_text("123 kg")  # 105 × (1 + 5/30)
    page.locator("#chart").focus()
    page.keyboard.press("ArrowLeft")
    expect(page.locator(".read strong")).to_have_text("117 kg")
    page.locator("#progress-select").select_option("bench")
    expect(page.locator(".empty")).to_contain_text("Bench Press")
    assert not page.errors, page.errors


def test_hold_to_confirm(browser):
    page = open_page(browser, OLD_DATA)
    hold(page, "Hold to mark as missed", 200)
    page.wait_for_timeout(900)
    assert len(stored(page, "pb_sessions")) == 3, "letting go early must do nothing"
    hold(page, "Hold to mark as missed", 1000)
    assert stored(page, "pb_sessions")[-1]["status"] == "missed"
    assert stored(page, "pb_cursors")["p1"] == {"dayIndex": 1, "completedCount": 11}

    # A click with no press before it (screen reader, switch) gets a normal confirm box
    page.once("dialog", lambda d: d.dismiss())
    page.evaluate("document.querySelector('[data-hold]').click()")
    assert len(stored(page, "pb_sessions")) == 4

    page.get_by_role("button", name="Start session").click()
    page.get_by_role("button", name="Log set 1 of 4").click()
    page.get_by_role("button", name="Hold to discard").focus()
    page.keyboard.down("Enter")
    page.wait_for_timeout(1000)
    page.keyboard.up("Enter")
    expect(page.get_by_role("button", name="Start session")).to_be_visible()
    assert len(stored(page, "pb_sessions")) == 4 and stored(page, "pb_draft") is None
    assert not page.errors, page.errors


def test_backup_moves_to_a_new_device(browser):
    page = open_page(browser, OLD_DATA)
    page.get_by_role("button", name="People", exact=True).click()
    with page.expect_download() as download:
        page.get_by_role("button", name="Export").click()
    backup = pathlib.Path(tempfile.mkdtemp()) / "backup.json"
    download.value.save_as(backup)
    assert json.loads(backup.read_text(encoding="utf8"))["sessions"] == OLD_DATA["pb_sessions"]

    fresh = open_page(browser)
    fresh.on("dialog", lambda d: d.accept())
    with fresh.expect_file_chooser() as chooser:
        fresh.get_by_role("button", name="Import a backup instead").click()
    chooser.value.set_files(backup)
    expect(fresh.locator("h1")).to_have_text("Heavy Lower")
    assert stored(fresh, "pb_sessions") == OLD_DATA["pb_sessions"]
    assert not page.errors + fresh.errors


def test_bodyweight_stays_at_zero(browser):
    data = json.loads(json.dumps(OLD_DATA))
    data["pb_cursors"]["p1"] = {"dayIndex": 3, "completedCount": 13}
    data["pb_sessions"].append({"id": "s4", "profileId": "p1", "date": "2026-12-11", "dayId": "d4", "dayLabel": "Pull + Heavy Deadlift",
        "status": "completed", "exercises": [{"exerciseId": "pullup", "sets": [{"weight": 0, "reps": 8, "rir": 2}]}]})
    page = open_page(browser, data)
    page.get_by_role("button", name="Start session").click()
    page.get_by_role("button", name="Pull-up / Lat Pulldown").click()
    expect(page.locator("#weight")).to_have_value("0")
    page.get_by_role("button", name="Log set 1 of 4").click()
    assert stored(page, "pb_draft")["session"]["exercises"][1]["loggedSets"][0]["weight"] == 0
    assert not page.errors, page.errors


def test_new_lifter_in_pounds(browser):
    page = open_page(browser)
    page.get_by_label("Name").fill("<b>Sam</b>")
    page.get_by_role("button", name="Purple").click()
    page.get_by_role("button", name="lb", exact=True).click()
    page.get_by_role("button", name="Start training").click()
    profile = stored(page, "pb_profiles")[0]
    assert (profile["name"], profile["color"], profile["unit"]) == ("<b>Sam</b>", "#7A5AA6", "lb")
    page.get_by_role("button", name="Start session").click()
    page.locator("#weight").fill("225")
    expect(page.locator("#bar .loadtext")).to_have_text("2 × 45 each side")
    page.locator("#weight").fill("40")
    expect(page.locator("#bar .loadtext")).to_have_text("Lighter than an empty 45 lb bar")
    # Calibration week adds 2 to the target of 2, and 4 is what gets logged by default
    expect(page.locator(".rir [aria-pressed=true]")).to_have_text("4")
    assert not page.errors, page.errors


if __name__ == "__main__":
    with sync_playwright() as p:
        chromium = p.chromium.launch(executable_path=os.environ.get("CHROME"))
        for name, test in list(globals().items()):
            if name.startswith("test_"):
                test(chromium)
                print("ok  ", name)
        chromium.close()
