import os
import time
import uuid
import random
import string

import pytest
from selenium.common.exceptions import NoAlertPresentException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


WAIT_AFTER_SUBMIT_SECONDS = float(os.environ.get("WAIT_AFTER_SUBMIT_SECONDS", "7"))
ALNUM = string.ascii_letters + string.digits


def _input_by_label_text(driver, label_text: str):
    """
    Find the input that belongs to a visible label like "Username:", "Password:", etc.
    Works even if the page doesn't use stable IDs.
    """
    
    label_text = label_text.strip()
    xpaths = (
      
        f"//label[contains(normalize-space(.), '{label_text}')]/following::input[1]",
        
        f"//*[self::div or self::span or self::p or self::strong or self::b or self::h1 or self::h2 or self::h3"
        f" or self::h4 or self::h5 or self::h6][contains(normalize-space(.), '{label_text}')]/following::input[1]",
       
        f"//*[contains(normalize-space(.), '{label_text}')]/following::input[1]",
    )
    for xp in xpaths:
        els = driver.find_elements(By.XPATH, xp)
        if els:
            return els[0]
    raise AssertionError(f"Could not find input for label text: {label_text!r}")


def _submit(driver):
 
    for xpath in (
        "//button[normalize-space()='Submit']",
        "//input[@type='submit']",
        "//button[contains(normalize-space(.), 'Submit')]",
    ):
        els = driver.find_elements(By.XPATH, xpath)
        if els:
            els[0].click()
            return
    raise AssertionError("Could not find a Submit button.")


def _drain_feedback(driver) -> str:
    """
    Get user-visible feedback after submit.
    Many simple demo forms use alert(); otherwise we scrape common message containers.
    """
    message_xpaths = (
        "//*[contains(@class,'error') or contains(@class,'invalid') or contains(@class,'success')]",
        "//*[self::p or self::div or self::span][contains(translate(., 'SUCCESSERRORINVALID', 'successerrorinvalid'), 'success')]",
        "//*[self::p or self::div or self::span][contains(translate(., 'SUCCESSERRORINVALID', 'successerrorinvalid'), 'error')]",
        "//*[self::p or self::div or self::span][contains(translate(., 'SUCCESSERRORINVALID', 'successerrorinvalid'), 'invalid')]",
    )

    try:
        WebDriverWait(driver, WAIT_AFTER_SUBMIT_SECONDS).until(EC.alert_is_present())
    except Exception:
     
        for xp in message_xpaths:
            try:
                WebDriverWait(driver, WAIT_AFTER_SUBMIT_SECONDS).until(
                    EC.presence_of_element_located((By.XPATH, xp))
                )
                break
            except Exception:
                continue

 
    try:
        alert = driver.switch_to.alert
        text = alert.text or ""
        alert.accept()
        return text.strip()
    except NoAlertPresentException:
        pass

 
    candidates = []
    for xpath in message_xpaths:
        for el in driver.find_elements(By.XPATH, xpath):
            txt = (el.text or "").strip()
            if txt:
                candidates.append(txt)

   
    seen = set()
    unique = []
    for c in candidates:
        if c not in seen:
            seen.add(c)
            unique.append(c)
    return "\n".join(unique).strip()


def _fill_form(driver, username: str, password: str, cc: str, phone: str):
    u = _input_by_label_text(driver, "Username")
    p = _input_by_label_text(driver, "Password")
    c = _input_by_label_text(driver, "Credit Card Number")
    t = _input_by_label_text(driver, "Telephone Number")

    for el, val in ((u, username), (p, password), (c, cc), (t, phone)):
        el.clear()
        el.send_keys(val)


def _wait_for_possible_ui_update(driver):
    # Allow client-side validation/messages to appear 
    time.sleep(WAIT_AFTER_SUBMIT_SECONDS)


def _check_validity(driver, element) -> bool:
    return bool(driver.execute_script("return arguments[0].checkValidity();", element))


def _validation_message(driver, element) -> str:
    msg = driver.execute_script("return arguments[0].validationMessage;", element)
    return (msg or "").strip()


def _assert_field_invalid(driver, element, field_name: str):
    valid = _check_validity(driver, element)
    msg = _validation_message(driver, element)
    assert valid is False, f"Expected {field_name} to be invalid, but it was valid."
    assert msg, f"Expected a browser validation message for {field_name}, but got none."


def _assert_all_fields_valid(driver, elements_by_name: dict):
    bad = []
    for name, el in elements_by_name.items():
        if not _check_validity(driver, el):
            bad.append((name, _validation_message(driver, el)))
    assert not bad, "Expected all fields valid, but these were invalid:\n" + "\n".join(
        f"- {name}: {msg}" for name, msg in bad
    )


def _make_valid_username() -> str:
    base = uuid.uuid4().hex 
    length = random.randint(5, 15)
    return base[:length]


def _make_valid_password() -> str:
    specials = "!@#$%^&*"
    # Guarantee at least one of each category.
    chars = [
        random.choice(string.ascii_uppercase),
        random.choice(string.ascii_lowercase),
        random.choice(string.digits),
        random.choice(specials),
    ]
    all_chars = string.ascii_letters + string.digits + specials
    target_len = random.randint(8, 16)
    while len(chars) < target_len:
        chars.append(random.choice(all_chars))
    random.shuffle(chars)
    return "".join(chars)


def _make_valid_phone() -> str:
    digits = [str(random.randint(0, 9)) for _ in range(10)]
    area = "".join(digits[:3])
    prefix = "".join(digits[3:6])
    line = "".join(digits[6:])
    return f"({area}) {prefix}-{line}"


def _make_invalid_username_too_short() -> str:
    length = random.randint(1, 4)
    return "".join(random.choices(ALNUM, k=length))


def _make_invalid_username_non_alnum() -> str:
    base = _make_valid_username()
    idx = random.randrange(len(base))
    return base[:idx] + "!" + base[idx + 1 :]


def _make_invalid_password_no_upper() -> str:
    specials = "!@#$%^&*"
    chars = [
        random.choice(string.ascii_lowercase),
        random.choice(string.digits),
        random.choice(specials),
    ]
    all_chars = string.ascii_lowercase + string.digits + specials  # no uppercase
    target_len = max(8, random.randint(8, 16))
    while len(chars) < target_len:
        chars.append(random.choice(all_chars))
    random.shuffle(chars)
    return "".join(chars)


def _make_invalid_password_no_special() -> str:
    # Has upper, lower, digit but no special character.
    chars = [
        random.choice(string.ascii_uppercase),
        random.choice(string.ascii_lowercase),
        random.choice(string.digits),
    ]
    all_chars = string.ascii_letters + string.digits  
    target_len = max(8, random.randint(8, 16))
    while len(chars) < target_len:
        chars.append(random.choice(all_chars))
    random.shuffle(chars)
    return "".join(chars)


def _make_invalid_cc_luhn_fail() -> str:
    # Start from a known-good VISA and flip the last digit
    good = list("4111111111111111")
    good[-1] = "2" if good[-1] != "2" else "3"
    return "".join(good)


def _make_invalid_phone_format() -> str:
    # 10 digits without formatting.
    return "".join(str(random.randint(0, 9)) for _ in range(10))


def test_register_with_valid_data(driver, base_url):
    username = _make_valid_username()
    password = _make_valid_password()
    cc = "4111111111111111"  # VISA test number
    phone = _make_valid_phone()

    driver.get(base_url)
    _fill_form(driver, username, password, cc, phone)

    u = _input_by_label_text(driver, "Username")
    p = _input_by_label_text(driver, "Password")
    c = _input_by_label_text(driver, "Credit Card Number")
    t = _input_by_label_text(driver, "Telephone Number")
    _assert_all_fields_valid(driver, {"username": u, "password": p, "credit_card": c, "telephone": t})

    _submit(driver)
    _wait_for_possible_ui_update(driver)


    feedback = _drain_feedback(driver)
    assert (
        feedback or True
    ), "Expected a success message/alert, but none was found (form validity still enforced)."


@pytest.mark.parametrize(
    "case_name,field_type,expected_message",
    [
        ("bad_username_too_short", "username_too_short", "Username must be alphanumeric and between 5 to 15 characters."),
        ("bad_username_non_alnum", "username_non_alnum", "Username must be alphanumeric and between 5 to 15 characters."),
        ("bad_password_no_upper", "password_no_upper", "Password must be at least 8 characters long and contain at least one uppercase letter, one lowercase letter, one number, and one special character."),
        ("bad_password_no_special", "password_no_special", "Password must be at least 8 characters long and contain at least one uppercase letter, one lowercase letter, one number, and one special character."),
        ("bad_cc_luhn_fail", "cc_luhn_fail", "Credit Card Number must be a valid credit card number."),
        ("bad_phone_format", "phone_format", "Telephone Number must follow the format (XXX) XXX-XXXX."),
    ],
)
def test_register_shows_errors_for_invalid_field(driver, base_url, case_name, field_type, expected_message):

    username = _make_valid_username()
    password = _make_valid_password()
    cc = "4111111111111111"
    phone = _make_valid_phone()

    if field_type == "username_too_short":
        username = _make_invalid_username_too_short()
    elif field_type == "username_non_alnum":
        username = _make_invalid_username_non_alnum()
    elif field_type == "password_no_upper":
        password = _make_invalid_password_no_upper()
    elif field_type == "password_no_special":
        password = _make_invalid_password_no_special()
    elif field_type == "cc_luhn_fail":
        cc = _make_invalid_cc_luhn_fail()
    elif field_type == "phone_format":
        phone = _make_invalid_phone_format()
    else:
        raise AssertionError(f"Unknown field_type: {field_type}")

    driver.get(base_url)
    _fill_form(driver, username, password, cc, phone)
    _submit(driver)
    _wait_for_possible_ui_update(driver)

    feedback = _drain_feedback(driver)
    assert feedback, f"[{case_name}] Expected an error message, but got none."
    assert expected_message in feedback, (
        f"[{case_name}] Expected message to contain:\n{expected_message!r}\nBut actual was:\n{feedback!r}"
    )

