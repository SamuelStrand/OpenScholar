import argparse
import asyncio
import json
from pathlib import Path

from pydantic import ValidationError
from sqlalchemy.exc import SQLAlchemyError

from app.apps.opportunities.cli import import_opportunities, verify_opportunity
from app.apps.submissions import cli as moderation
from app.core.config import Settings
from app.core.exceptions import ApplicationError
from app.main import app


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m app.cli")
    commands = parser.add_subparsers(dest="command", required=True)
    importer = commands.add_parser("import-opportunities", help="Insert validated catalog records")
    importer.add_argument("file", type=Path)
    schema = commands.add_parser("export-openapi", help="Write the live application schema")
    schema.add_argument("file", type=Path)
    verify = commands.add_parser(
        "verify-opportunity", help="Record a maintainer check against the official source"
    )
    verify.add_argument("slug")

    review = commands.add_parser("submissions", help="Private moderation of community submissions")
    actions = review.add_subparsers(dest="action", required=True)
    listing = actions.add_parser("list", help="List submissions, oldest first")
    listing.add_argument(
        "--status", default="pending", choices=["pending", "approved", "rejected", "all"]
    )
    listing.add_argument("--limit", type=int, default=50, choices=range(1, 501), metavar="1-500")
    show = actions.add_parser("show", help="Show one submission, including private fields")
    show.add_argument("id", type=moderation.parse_id)
    approve = actions.add_parser("approve", help="Publish a pending submission (unverified)")
    approve.add_argument("id", type=moderation.parse_id)
    approve.add_argument("--slug", help="Public slug. Defaults to one derived from the title")
    approve.add_argument("--note", help="Private moderation note")
    reject = actions.add_parser("reject", help="Reject a pending submission")
    reject.add_argument("id", type=moderation.parse_id)
    reject.add_argument("--note", help="Private moderation note")
    return parser


def run_moderation(args: argparse.Namespace, settings: Settings) -> str:
    async def use_case(service: moderation.ModerationService) -> str:
        if args.action == "list":
            items = await service.list(moderation.parse_status(args.status), args.limit)
            lines = [moderation.summary_line(item) for item in items]
            return "\n".join(lines) or f"No {args.status} submissions."
        if args.action == "show":
            return moderation.details(await service.show(args.id))
        if args.action == "approve":
            item = await service.approve(args.id, args.slug, args.note)
            return f"Approved {item.id}. Published opportunity {item.opportunity_id} (unverified)."
        item = await service.reject(args.id, args.note)
        return f"Rejected {item.id}."

    return asyncio.run(moderation.in_transaction(settings, use_case))


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    try:
        if args.command == "export-openapi":
            args.file.write_text(json.dumps(app.openapi(), indent=2) + "\n", encoding="utf-8")
            return
        settings = Settings()
        if args.command == "submissions":
            print(run_moderation(args, settings))
        elif args.command == "verify-opportunity":
            when = asyncio.run(verify_opportunity(args.slug, settings))
            print(f"Marked {args.slug} verified at {when:%Y-%m-%d %H:%M} UTC.")
        else:
            added, skipped = asyncio.run(import_opportunities(args.file, settings))
            print(f"Imported {added} opportunities. Skipped {skipped} existing slugs.")
    except ApplicationError as exc:
        parser.exit(1, f"{exc.message}\n")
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
