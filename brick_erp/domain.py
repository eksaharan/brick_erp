"""Pure calculations used by controllers and tested without Frappe."""
from decimal import Decimal, ROUND_HALF_UP

def dec(value):
    return Decimal(str(value or 0))

def good_quantity(total, loss):
    total, loss = dec(total), dec(loss)
    if total <= 0 or loss < 0 or loss > total:
        raise ValueError("Input must be positive and loss must be between zero and input.")
    return int(total - loss)

def require_available(requested, available):
    if dec(requested) <= 0 or dec(requested) > dec(available):
        raise ValueError(f"Quantity must be positive and cannot exceed available quantity ({available}).")

def grade_total(total, a, b, c, reject):
    values = [dec(x) for x in (a, b, c, reject)]
    if dec(total) <= 0 or any(v < 0 for v in values) or sum(values) != dec(total):
        raise ValueError("First, second, third class and rejected quantities must total bricks graded.")
    return int(sum(values[:3]))

def wage(basis, piece_qty, days, rate):
    p, d, r = map(dec, (piece_qty, days, rate))
    if r <= 0:
        raise ValueError("Wage rate must be positive.")
    if basis == "Piece Rate" and p > 0 and d == 0:
        amount = p * r / 1000
    elif basis == "Daily Wage" and 0 < d <= 1 and p == 0:
        amount = d * r
    else:
        raise ValueError("Enter only positive pieces for piece-rate work or up to one day for daily wages.")
    return amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

def settlement(gross, advances, recovery):
    gross, advances, recovery = map(dec, (gross, advances, recovery))
    if gross < 0 or advances < 0 or not 0 <= recovery <= min(gross, advances):
        raise ValueError("Advance recovery cannot exceed gross wages or unrecovered advances.")
    return (gross - recovery).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
