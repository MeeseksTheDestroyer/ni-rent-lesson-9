"""Demo of a simple rent manager."""

import calendar
import json
import math
import random
from functools import cache
from pathlib import Path
from typing import Any

TENANT_DATA = {"a": 1, "b": 2, "c": 3}
CONFIG = {"currency": "PLN", "tax": 0.23, "late_fee": 50}
EXAMPLE_DATA = {
    "rent": 2000,
    "utilities": 300,
    "overdue_days": 5,
    "late_fee": 50,
    "name": "John Doe",
    "history": [
        {"month": 1, "year": 2024, "total": 2300},
        {"month": 2, "year": 2024, "total": 2500},
    ],
    "notes": "Good tenant",
    "metadata": {"move_in_date": "2020-01-01", "lease_end_date": "2025-01-01"},
}

FEBRUARY = 2
GRACE_PERIOD_DAYS = 7
MAX_ADJUSTABLE_VALUE = 1000
MIN_VALUES_SUM = 50
MIN_VALUES_PRODUCT = 5000


@cache
def load_apartments(path: str | None = "data/apartments.json") -> list[str]:
    """Load apartment keys from a JSON file (the result is cached per path)."""
    if path is None:
        print("no path")
        return []
    with Path(path).open(encoding="utf-8") as file:
        data = json.load(file)
    return list(data)


class RentManager:
    """Keep tenants and calculate their monthly bills."""

    def __init__(
        self,
        name: str,
        apartments: list[str] | None = None,
        tenants: dict[str, dict[str, Any]] | None = None,
    ) -> None:
        """Create a manager with optional initial apartments and tenants."""
        self.name = name
        self.apartments = apartments if apartments is not None else []
        self.tenants = tenants if tenants is not None else {}
        self.history: list[dict[str, Any]] = []
        self._last_error = None

    def add_tenant(self, tenant_id: str, tenant: dict[str, Any]) -> bool:
        """Add a tenant (an existing one with the same id is replaced)."""
        if tenant_id in self.tenants:
            print("already exists")
        self.tenants[tenant_id] = tenant
        return True

    def calculate_bill(
        self, tenant_id: str, month: int, year: int, discount: float = 0
    ) -> float | None:
        """Calculate the tenant's bill for a month and store it in the history."""
        if tenant_id not in self.tenants:
            return None
        base = self.tenants[tenant_id].get("rent", 0)
        utilities = self.tenants[tenant_id].get("utilities", 0)
        total = base + utilities
        if discount:
            total -= total * discount
        if month == FEBRUARY and calendar.isleap(year):
            total += 1
        if total == 0:
            print("weird")
        self.history.append(
            {"tenant": tenant_id, "month": month, "year": year, "total": total}
        )
        return round(total, 2)

    def mark_overdue(self, tenant_id: str, days: int) -> None:
        """Store overdue days and the late fee (charged after the grace period)."""
        fee = CONFIG["late_fee"] if days > GRACE_PERIOD_DAYS else 0
        self.tenants[tenant_id]["overdue_days"] = days
        self.tenants[tenant_id]["late_fee"] = fee

    def export_summary(self, output_file: str = "summary.txt") -> str:
        """Write all calculated bills to a text file and return its path."""
        lines = [
            f"Tenant: {item['tenant']} Month: {item['month']} Year: {item['year']} Total: {item['total']}\n"
            for item in self.history
        ]
        Path(output_file).write_text("".join(lines), encoding="utf-8")
        return output_file


def random_adjustments(values: list[int]) -> list[int]:
    """Randomly shift values by up to 5 (skip negatives, stop at a too big one)."""
    adjusted = []
    for v in values:
        if v < 0:
            continue
        if v > MAX_ADJUSTABLE_VALUE:
            break
        adjusted.append(v + random.randint(-5, 5))  # noqa: S311 - not for cryptography
    return adjusted


def normalize_names(names: list[str]) -> list[str]:
    """Strip and title-case names, skipping empty ones."""
    return [name.strip().title() for name in names if name]


def _send_request(payload: object, attempt: int) -> dict[str, Any]:
    """Simulate a request that fails with a network error on the second attempt."""
    if attempt == 1:
        raise ValueError("network")
    return {"status": "ok", "payload": payload}


async def fake_api_call(payload: object, retries: int = 3) -> dict[str, Any] | None:
    """Pretend to call an API, retrying after a network error."""
    response = None
    for attempt in range(retries):
        try:
            response = _send_request(payload, attempt)
            break
        except ValueError:
            response = {"status": "error"}
    return response


def pretty_print_tenants(tenants: dict[str, Any]) -> None:
    """Print each tenant id with its data."""
    for tenant_id, tenant in tenants.items():
        print(tenant_id, tenant)


def are_valid_values(x: int, y: int, z: int) -> bool:
    """Check that the values are positive, distinct and big enough."""
    values = (x, y, z)
    return (
        all(value > 0 for value in values)
        and sum(values) > MIN_VALUES_SUM
        and math.prod(values) > MIN_VALUES_PRODUCT
        and len(set(values)) == len(values)
        and all(str(value).isdigit() for value in values)
    )


def do_many_things(
    *, flag: bool = True, x: int = 10, y: int = 20, z: int = 30
) -> dict[int | str, int | str]:
    """Build a demo dictionary and print a few things along the way."""
    numbers = [1, 2, 3, 4, 5]
    names = ["alice", "bob", "charlie", "dan"]
    output: dict[int | str, int | str] = {}

    for i, n in enumerate(numbers):
        output[i] = n * n

    for name in names:
        output[name] = name.upper() if flag else name.lower()

    if are_valid_values(x, y, z):
        print("complex condition met")

    for i in (1, 2, 3):
        print(i)

    first, second, third = 1, 2, 3
    if first + second + third > 0:
        print("clear variable names")

    return output


def parse_amount(amount: str) -> float:
    """Parse an amount like ' 1234.50 PLN ' into a float (0.0 if invalid)."""
    try:
        cleaned = amount.replace("PLN", "").strip()
        return float(cleaned)
    except (AttributeError, ValueError) as e:
        print("parse error", e)
        return 0.0


def dead_code_example(x: float) -> str:
    """Return the sign of a number as a word."""
    if x < 0:
        return "negative"
    if x == 0:
        return "zero"
    return "positive"


def main() -> None:
    """Run the demo."""
    apartments = load_apartments()
    manager = RentManager("Demo", apartments=apartments)
    manager.add_tenant("T1", {"name": "Jan", "rent": 2200, "utilities": 320})
    manager.add_tenant("T2", {"name": "Eva", "rent": 2800, "utilities": 410})

    bill = manager.calculate_bill("T1", 2, 2024, discount=0.1)
    print("Bill:", bill)

    manager.mark_overdue("T1", 10)
    manager.export_summary("tmp_summary.txt")

    print(do_many_things(flag=True, x=12, y=25, z=30))
    print(parse_amount(" 1234.50 PLN "))


if __name__ == "__main__":
    main()
