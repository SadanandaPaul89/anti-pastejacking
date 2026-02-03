from __future__ import annotations

from .app import PastejackGuardApp


def main() -> int:
    app = PastejackGuardApp()
    return app.run()


if __name__ == "__main__":
    raise SystemExit(main())
