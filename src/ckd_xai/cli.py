"""Command line entry point: download, train, serve."""

import argparse
import logging
import sys

from ckd_xai.data import nhanes


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="ckd-xai", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    download = commands.add_parser("download", help="fetch the NHANES files from the CDC")
    download.add_argument("--force", action="store_true", help="replace files already present")
    commands.add_parser("train", help="train, evaluate and export the models")
    serve = commands.add_parser("serve", help="run the API and the dashboard")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8000)
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

    try:
        if args.command == "download":
            nhanes.download(force=args.force)
        elif args.command == "train":
            from ckd_xai.modeling import train

            report = train.run()
            served = report["models"][report["served"]]
            print(
                f"Test PR-AUC {served['test']['pr_auc']['value']:.3f}, "
                f"ROC-AUC {served['test']['roc_auc']['value']:.3f}, "
                f"sensitivity {served['test_at_threshold']['sensitivity']:.2f} "
                f"at threshold {served['threshold']:.3f}"
            )
        else:
            import uvicorn

            uvicorn.run(
                "ckd_xai.serving.api:create_app", factory=True, host=args.host, port=args.port
            )
    except (OSError, ValueError, KeyError) as error:
        # str() of a KeyError is its message in quotes.
        message = error.args[0] if isinstance(error, KeyError) else error
        print(f"ckd-xai: {message}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
