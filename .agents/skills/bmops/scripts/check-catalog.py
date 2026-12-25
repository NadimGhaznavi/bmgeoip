"""Check a saved BMOps catalog without contacting the service."""
import argparse
import json
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("application")
    parser.add_argument("environment")
    parser.add_argument("service")
    parser.add_argument("--operation")
    args = parser.parse_args()
    try:
        data = json.load(sys.stdin)
    except (ValueError, RecursionError):
        sys.exit("Invalid catalog JSON. Stop and check the discovery result.")
    if not isinstance(data, dict) or type(data.get("protocol")) is not int or data["protocol"] != 1:
        sys.exit("Unsupported catalog protocol. This skill requires protocol 1.")
    if (data.get("application"), data.get("environment")) != (args.application, args.environment):
        sys.exit("Unexpected application or environment. Stop and check the scope.")
    services = data.get("services")
    if not isinstance(services, dict) or not isinstance(services.get(args.service), dict):
        sys.exit(f"{args.service} unavailable. Report the gap to BMOps and preserve existing services.")
    operations = services[args.service].get("operations")
    if not isinstance(operations, list) or not all(isinstance(op, str) for op in operations):
        sys.exit("Invalid service operations. Stop and check the client and server versions.")
    if args.operation and args.operation not in operations:
        sys.exit("Operation unavailable to this caller. Check the role and enrollment state.")
    print(json.dumps({"service": args.service, "operations": operations}))


if __name__ == "__main__":
    main()
