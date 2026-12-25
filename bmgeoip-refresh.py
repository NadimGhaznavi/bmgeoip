#!/usr/bin/env python3
"""Run one native timer tick. Standby and already completed slots are successful no-ops."""
import argparse
from pathlib import Path
from socket import gethostname

from bmgeoip.activity.Refresh import refresh
from bmgeoip.interface.DbMgr import DbMgr
from bmgeoip.interface.GeoIpSource import GeoIpSource
from bmgeoip.interface.RefreshDb import RefreshDb


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--database-env', type=Path, required=True)
    parser.add_argument('--scratch', type=Path, required=True)
    parser.add_argument('--time-zone', default='America/Toronto')
    args = parser.parse_args()
    db = DbMgr(args.database_env, cluster=True)
    try:
        db.require_primary()
        if refresh(RefreshDb(db), GeoIpSource(), gethostname(), args.scratch, args.time_zone):
            print('Published both GeoIP families.', flush=True)
    finally:
        db.close()


if __name__ == '__main__':
    main()
