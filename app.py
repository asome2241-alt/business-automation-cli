from __future__ import annotations

import json

from business_automation_cli.automation_toolkit import run_all


def main() -> None:
    generated = run_all()
    print(json.dumps(generated, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
