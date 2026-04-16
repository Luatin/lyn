from __future__ import annotations

import json
import sys
from dataclasses import asdict
from pathlib import Path


BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.domain.agent.providers.threatbook_lookup import _lookup_url_with_threatbook_sync  # noqa: E402


def main() -> int:
    if len(sys.argv) < 2:
        print(json.dumps({"error": "missing target url"}, ensure_ascii=False))
        return 2

    target_url = sys.argv[1]
    result = _lookup_url_with_threatbook_sync(target_url)
    print(json.dumps(asdict(result), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
