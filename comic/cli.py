"""CLI entry point: python -m comic "essay.txt" """
import argparse
import sys
from pathlib import Path

from comic.pipeline import ComicPipeline
from comic.config import check_requirements, OUTPUT_DIR


def main():
    parser = argparse.ArgumentParser(
        prog="comic",
        description="Convert student essays into AI-generated manga comics",
    )
    parser.add_argument("essay", help="Path to the essay text file")
    parser.add_argument("--author", "-a", default="", help="Author name (e.g. '六仁 何倩頭')")
    parser.add_argument("--output", "-o", default=str(OUTPUT_DIR), help="Output directory")
    parser.add_argument("--preview", action="store_true", help="Preview only (no credits used)")
    parser.add_argument("--analyze-only", action="store_true", help="Run story analysis only (Phase 0)")
    parser.add_argument("--max-panels", type=int, default=0, help="Maximum number of panels (0 = unlimited)")
    parser.add_argument("--skip-generation", action="store_true", help="Skip image generation (Phase 2)")

    args = parser.parse_args()

    # Read essay
    essay_path = Path(args.essay)
    if not essay_path.exists():
        print(f"Error: Essay file not found: {essay_path}")
        sys.exit(1)
    essay_text = essay_path.read_text(encoding="utf-8")

    # Check requirements
    if not args.preview and not args.analyze_only:
        missing = check_requirements()
        if missing:
            print(f"Error: Missing environment variables: {', '.join(missing)}")
            print("Set them in .env or as environment variables.")
            sys.exit(1)

    # Run pipeline
    pipeline = ComicPipeline(
        essay_text=essay_text,
        author=args.author,
        output_dir=args.output,
        max_panels=args.max_panels,
    )

    if args.analyze_only:
        result = pipeline.run_analyze_only()
        result.print_report()
    elif args.preview:
        result = pipeline.run_preview()
        result.print_report()
    else:
        result = pipeline.run(skip_generation=args.skip_generation)
        if result.success:
            print(f"\n✅ Comic generated: {result.output_html}")
        else:
            print(f"\n⚠️  Partial success: {result.summary}")
            sys.exit(1)


if __name__ == "__main__":
    main()