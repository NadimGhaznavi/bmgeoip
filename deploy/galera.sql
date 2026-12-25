-- Apply once in a new, separately provisioned BMGeoIP catalog. No native tables.
CREATE TABLE GeoIpRefresh (
  singleton TINYINT NOT NULL PRIMARY KEY CHECK (singleton = 1),
  epoch BIGINT UNSIGNED NOT NULL DEFAULT 0,
  heartbeat BIGINT UNSIGNED NOT NULL DEFAULT 0,
  owner VARCHAR(255),
  expires DATETIME(6),
  completed_slot DATE,
  completed_at DATETIME(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT INTO GeoIpRefresh (singleton) VALUES (1);

CREATE TABLE GeoIpImport (
  version TINYINT PRIMARY KEY CHECK (version IN (4,6)),
  epoch BIGINT UNSIGNED NOT NULL,
  records BIGINT UNSIGNED NOT NULL,
  checksum CHAR(64) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE GeoIpRows (
  epoch BIGINT UNSIGNED NOT NULL,
  ip_version VARCHAR(1) NOT NULL,
  ordinal BIGINT UNSIGNED NOT NULL,
  start_ip LONGTEXT NOT NULL, end_ip LONGTEXT NOT NULL,
  continent LONGTEXT NOT NULL, country_code LONGTEXT NOT NULL, country LONGTEXT NOT NULL,
  state LONGTEXT NOT NULL, city LONGTEXT NOT NULL, zip LONGTEXT NOT NULL, timezone LONGTEXT NOT NULL,
  latitude LONGTEXT NOT NULL, longitude LONGTEXT NOT NULL, accuracy LONGTEXT NOT NULL, source LONGTEXT NOT NULL,
  range_key VARBINARY(17) NOT NULL, start_packed VARBINARY(16) NOT NULL, end_packed VARBINARY(16) NOT NULL,
  PRIMARY KEY (epoch, ip_version, ordinal),
  INDEX GeoIp_range (ip_version, range_key, epoch)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE SQL SECURITY DEFINER VIEW GeoIp AS
  SELECT r.* FROM GeoIpRows r STRAIGHT_JOIN GeoIpImport i
    ON i.epoch = r.epoch AND r.ip_version = CAST(i.version AS CHAR CHARACTER SET utf8mb4) COLLATE utf8mb4_unicode_ci;
