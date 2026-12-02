import argparse
import asyncio
import json
from pathlib import Path

from pydantic import ValidationError
from sqlalchemy.exc import SQLAlchemyError

from app.apps.opportunities.cli import import_opportunities
from app.core.config import Settings
from app.main import app


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m app.cli")
    commands = parser.add_subparsers(dest="command", required=True)
    importer = commands.add_parser("import-opportunities", help="Insert validated catalog records")
    importer.add_argument("file", type=Path)
    schema = commands.add_parser("export-openapi", help="Write the live application schema")
    schema.add_argument("file", type=Path)
    args = parser.parse_args()

    try:
        if args.command == "export-openapi":
            args.file.write_text(json.dumps(app.openapi(), indent=2) + "\n", encoding="utf-8")
            return

        added, skipped = asyncio.run(import_opportunities(args.file, Settings()))
        print(f"Imported {added} opportunities. Skipped {skipped} existing slugs.")
    except ValidationError as exc:
        for error in exc.errors(include_input=False, include_context=False, include_url=False):
            location = ".".join(map(str, error["loc"])) or "dataset"
            print(f"{location}: {error['msg']}")
        parser.exit(1, "Input validation failed.\n")
    except (OSError, SQLAlchemyError) as exc:
        parser.exit(
            1, f"Command failed ({type(exc).__name__}). Check file and database settings.\n"
        )


if __name__ == "__main__":
    main()
