# External DNS service reconciliation

Updated: November 3, 2026

Firewall terminology: references in this document to an “external firewall”
mean the `/ip firewall filter` section on the applicable CORE RouterOS router.
There is no separate external firewall appliance.

## PBX sender identity, Internal only (December 12, 2026)

The operator authorized the existing PBX VM26006 sender name's Internal A
record to its currently assigned address. On primary CT25100 the static
Internal zone was backed up, the single record and a newer serial were
validated, and that zone was reloaded. All four Internal authorities returned
the expected address with matching serials. The protected pre-change copy is
`/root/mail-pbx-d245-20261212T013611Z/internal-zone.before` on CT25100.
External DNS was not changed.

MAIL's resolver still returned NXDOMAIN during bounded verification, so
replication does not establish MAIL resolution or delivery. If rollback is
authorized, remove only this record under a newer serial, validate and reload
the Internal zone, and verify replication; do not restore the old whole zone
over later changes. See the MAIL rejection-notification operation record.

## TIC S3 publication (November 3, 2026)

The operator approved External A `s3-tic.intelisis.com.ar` ->
`138.121.101.15`, TTL 300. External `intelisis.com.ar` serial `2026110301`
was verified on primary CT 25100 and secondary CT 26100; Cloudflare and
Google public resolvers returned the new address. The primary's pre-change
zone backup is
`/var/lib/bind/intelisis.com.ar.External.hosts.pre-s3-tic-20261103`.
The dynamic zone was frozen, backed up, checked with `named-checkzone`,
then thawed; no TSIG/update-policy changes were made.

**Internal correction, 15:09 UTC:** the owner required the same high-port
hostname access as COR. Internal `s3-tic` now resolves to the TIC router,
`10.8.0.61`, TTL 300, rather than directly to guest `192.168.27.28`.
Both Internal authorities loaded serial `2026110301`. The Internal-only
`s3.intelisis.com.ar` CNAME still points to `s3-tic`; it remains absent
externally. This supersedes the earlier decision to retain direct Internal
DNS, which prevented normal `s3-tic:20284` access.

TIC CORE now has ten paired internal/public destination-NAT rules on
`10.8.0.61` and `138.121.101.15`: `20282 -> 443`, `20283 -> 22`,
`20284 -> 9443`, `20285 -> 9444`, and `20286 -> 9445`, all targeting
`192.168.27.28`. Five forward accepts precede the TLS-host drop. Source
addresses are temporarily unrestricted by explicit approval; application
authentication and guest key-only SSH were retained. No HTTP or public
review-UI NAT was added.

The owner separately approved native-port compatibility only on the
internal router address. One additional destination-NAT rule preserves
ports `22,443,9443-9446` on `10.8.0.61`, forwarding unchanged ports to
`192.168.27.28`. A forward accept for destination-NAT TCP 9446 precedes
the TLS-host drop; other native ports reuse the existing S3 accepts.
There is no equivalent native-port rule on `138.121.101.15`. This preserves
native clients, both Internal hostnames, the existing review URL and the
Cordoba replication tunnel without guest/service changes.

All three high-port GUI roots returned authenticated HTTP `200` with the
project-local credentials, trusted TLS and normal Internal DNS. API `20282`
returned anonymous `403`; high-port SSH returned the guest banner. All five
native HTTPS listeners passed trusted TLS through the internal router
(API `403`, GUIs/review `401`). A new SSH tunnel from Cordoba using unchanged
replication credentials and pinned host keys resolved `s3-tic` to `10.8.0.61`
and returned Filer HEAD `200`. The temporary probe was stopped; production
replication, its tunnel and SeaweedFS retained their PIDs and zero restarts.

All four internal-router HTTPS paths returned expected anonymous API `403`
or GUI `401` with validated TLS; TCP 20283 returned the SSH banner.
Public-address connections from the Centro development workstation timed
out, as did existing Mantis and Network Manager public ports on the same
TIC address. Public end-to-end acceptance remains unverified; this change
did not modify unrelated routing to work around that source/path issue.

Router rollback exports: `before-s3-tic-publication-20261103.rsc` and
`before-s3-tic-internal-dns-20261103.rsc`, retained on TIC only.
Publication rules are tagged `S3 TIC publication 2026-11-03`; the two new
compatibility rules are tagged `S3 TIC internal compatibility 2026-11-03`
(NAT `*31`, filter `*35`, separate rule namespaces).
The static Internal zone backup is
`/var/lib/bind/intelisis.com.ar.Internal.hosts.pre-s3-tic-router-20261103`;
the corrected zone passed `named-checkzone` before `rndc reload`.

To roll back the Internal correction, restore only the `s3-tic` Internal
A to `192.168.27.28` under a newer serial, validate/reload and verify both
authorities, then allow cached TTLs to expire before disabling the two
compatibility rules. A publication-only rollback disables the paired
high-port NAT rules and removes the External A under a newer serial;
retain shared forward accepts while native compatibility uses them.
Preserve the Internal-only alias, replication and writer/mirror roles.
Do not restore an entire historical zone/router export over later changes.

## OCC DNS unification (October 20, 2026)

The operator approved `occ.intelisis.com.ar` resolving to public address
`138.121.102.15` in both views, retaining existing HTTPS port `21202` and
SSH port `21203`. This OCC-specific exception permits standard Chatwoot
webhooks through unmodified SafeFetch without enabling global private-network
requests. It does not change the Intelisis private-use audience classification
or any other service's DNS policy.

The Internal A record on primary CT 25100 changed from `10.8.0.11` to
`138.121.102.15`, TTL 300, with SOA serial `2026102001`. `named-checkzone`
passed before activation; secondary CT 26100 replicated the same serial
and address. The original static Internal zone is backed up on the primary
at `/var/lib/bind/intelisis.com.ar.Internal.hosts.pre-occ-public-20261020`.
The already-correct External record and its dynamic zone were not modified;
public resolver verification still returns `138.121.102.15`.

On OCC CT 26120, the exact private hosts override was removed and
`/etc/.pve-ignore.hosts` prevents Proxmox from regenerating it. Guest hostname
and interface address remain unchanged. Guest recursive DNS was changed to
`192.168.26.100`, then `192.168.25.100`, in both the running resolver file
and persistent Proxmox configuration after checking public and internal
dependency resolution. The former guest resolvers returned NXDOMAIN
(`192.168.20.11`) or a stale old address (`192.168.20.21`); those shared
resolvers were not altered. Other clients may retain stale/negative answers.

OCC's normal DNS-based HTTPS login returned HTTP 200 with valid TLS, and
an actual Rails SafeFetch request succeeded without private-network bypass.
No NAT, firewall, new DNS hostname, or TLS certificate changes were required.
Signed bot delivery remains a separate acceptance step.

## Operator-directed status (October 17, 2026)

- GPS now uses `gps.intelisis.com.ar` as its canonical DNS and guest hostname.
  Both Internal authorities resolve it to `192.168.25.8`; External DNS resolves
  it to `138.121.100.2`. The legacy `gps.aero.com.ar` name remains published
  to the same endpoints. Both Intelisis zone views use serial `2026101701` on
  both authorities, and public resolvers return the External address. The
  dedicated environment SSH key path, `138.121.100.2:20083` ->
  `192.168.25.8:22`, the dedicated public address, and all existing client
  ports remain unchanged. The existing certificate lineage now covers both
  names; public HTTPS returned `200` with successful TLS verification for each,
  and HTTP redirects use the new canonical name. After an approved Mosquitto
  restart, the internal listener `192.168.25.8:8883` passed strict certificate
  chain and hostname validation for both names; port `8883` is not exposed by
  the existing public NAT rules. The October 16 operator confirmation of GPS
  protocol-level ingestion remains valid; no synthetic telemetry was sent.
- Ollama at `192.168.27.10` is internal-only:
  `ollama.intelisis.com.ar` resolves in the Internal view only. Public
  resolution remains NXDOMAIN; no Ollama public address assignment, route, or
  NAT is configured. The retired `.101.4` address is not reserved for Ollama.
- Prestoprenda remains customer-DNS-owned. The operator confirmed that its
  external DNS and service path are already verified; no Internal DNS record
  or local DNS cutover is pending.
- CEIS HTTP/HTTPS checks passed on October 16; HTTPS returned `200 OK` with a
  valid `ceis.polodesalud.com.ar` certificate. The operator confirms CEIS was
  and remains operational. The live CEIS destination-NAT rule was then
  restricted to TCP `80`/`443` only; unused TCP `12321`/`12323` were removed.
  UDP `12321` is also unused and is not published or tested.
- Mantis public TCP `20502` and `20503` connected from this workstation on
  October 16. HTTPS certificate validation passed and `HEAD /` redirected to
  `/login_page.php`; SSH returned an OpenSSH banner. This verifies transport
  reachability from this vantage. A subsequent authenticated web login using
  locally stored credentials reached `/my_view_page.php` with TLS verification
  enabled. No issue or customer records were read or changed. The operator
  confirms all ingress access control is enforced by the external firewall.
- On October 16, the operator directed retirement of
  `projects.intelisis.com.ar` from all managed DNS views. The Internal and
  External A records and External PTR were removed. Both DNS authorities now
  serve the updated zones; the Projects guest remains deprecated and powered
  off. Its router assignment and broad destination NAT were not changed by
  this DNS-scoped action.
- S3 DNS analysis and any DNS cutover are deferred until the ongoing load
  balancer deployment is complete. That deployment is outside DNS_ENVIRONMENT
  scope; the current S3 DNS state remains unchanged pending a later review.
- Pro3D remains owner-managed and is outside DNS_ENVIRONMENT scope. Its BIND
  retirement is complete; no delegation, service, or further DNS changes are
  pending from this project.
- The deprecated `groupware.aero.com.ar` A record was removed from the Internal
  `aero.com.ar` zone on October 16. Both Internal authorities now return
  authoritative NXDOMAIN at SOA `2026101601`. Public resolvers already returned
  NXDOMAIN before the update, so there was no External owner record to remove;
  the External SOA remains `2026101402`. The `mail.aero.com.ar` record still
  resolves to the approved Mailcow service in both views, and the guest at
  `192.168.25.40` was not changed.

### Projects DNS retirement verification (October 16, 2026)

The operator approved removing `projects.intelisis.com.ar` from every
DNS_ENVIRONMENT view. The primary CT `25100` removed Internal A
`192.168.26.10`, External A `138.121.102.6`, and the External PTR for
`138.121.102.6`. The deprecated guest remains powered off; RouterOS address,
route, and destination-NAT state were not changed.

The affected zones were backed up in the root-only directory
`/root/dns-projects-record-retirement-20261016/` on CT `25100`. Zone
validation passed. The Internal `intelisis.com.ar` SOA is `2026101602` on both
authorities; the External SOA is `2026101601` on both authorities; and
`102.121.138.in-addr.arpa` is at `1513198929` on both authorities. Both
Internal authorities return authoritative NXDOMAIN for the hostname. Public
recursive checks now return NXDOMAIN for both A and PTR queries. Google Public
DNS briefly retained a cached PTR answer after publication, but subsequent
checks against both Google and Cloudflare confirmed that cache has expired.

## Scope and evidence

The October 13 Mantis recovery and Lujan service details below are historical
snapshots. The current October 14 cutover status later in this document
supersedes any earlier statement that Mantis still uses Lujan or that TIC
migration is paused.

The October 12 audit snapshot reconciled public IPv4 identities observed in the
authoritative External DNS views with live address and destination-NAT state
on the four CORE routers. Its counts are historical; the current ledger below
also includes router A records published on October 13.

The live dynamic zones were compiled with their journals on DNS primary CT
`25100`. That October 12 snapshot contained:

- 25 A records using 14 unique forward addresses;
- 23 CNAME records;
- four MX records;
- ten PTR records; and
- 16 reconciled public addresses.

The post-retirement October 14 External forward-zone snapshot contains 26 A
records using 16 unique addresses, 18 CNAME records, and three MX records.
The machine-readable source is `config/external_dns_reconciliation.yaml`; it
records 18 public identities reconciled with router assignments, including
PTR-only and router identities.

## Live inspection follow-up (October 13, 2026)

Read-only checks on the primary (CT `25100` on `pve-upr-3-luj`) and secondary
(CT `26100` on `pve-upr-3-cen`) confirmed matching primary/secondary serials
for each replicated zone. The forward zones have distinct Internal and
External serials where their view data differs:

| Forward zone | Internal serial | External serial |
| --- | ---: | ---: |
| `intelisis.com.ar` | `2026101304` | `2026101304` |
| `aero.com.ar` | `2026101102` | `2026101109` |
| `polodesalud.com.ar` | `2026101103` | `2026101103` |

The four reverse zones are declared for the External view only, so the
inspector checks them against the two External endpoints rather than the
Internal view servers. ARIN authoritative servers `r.arin.net` and `u.arin.net`
confirmed delegation of all four `/24` reverse zones to
`ns1.intelisis.com.ar` and `ns2.intelisis.com.ar` (TTL 172800).

Read-only inspection through the PVE hosts and `pct exec` confirmed the
primary is running with the reverse zones loaded as primaries and the
secondary is running with them loaded as secondaries. Their SOA responses,
queried with the configured External TSIG identity, carried the authoritative
answer (`AA`) flag and matching serials:

| Reverse zone | Primary and secondary serial |
| --- | ---: |
| `100.121.138.in-addr.arpa` | `1503626321` |
| `101.121.138.in-addr.arpa` | `2026100602` |
| `102.121.138.in-addr.arpa` | `1513198928` |
| `103.121.138.in-addr.arpa` | `1513198889` |

The pre-cleanup October 14 authenticated External AXFR found nine PTR records
across the four reverse zones. It confirmed that the retired Mailcow pilot PTR
at `138.121.100.8` is gone, and exposed a stale PTR at `138.121.101.4` pointing
to `database.intelisis.com.ar`.

The earlier unsigned probes originated from the Development environment, whose
route uses source `192.168.27.15`. This falls within BIND's configured
RFC1918 `localnet` ACL and can select the Internal view even when a query is
sent to a public DNS address. The earlier unsigned SOA comparison therefore
observed Internal serials and did not verify the External forward view.
Reverse zones are intentionally absent from the Internal view, so those
non-authoritative referrals did not indicate a public reverse-DNS outage. The
CLI's unsigned `inspect` check is source/view dependent and does not enumerate
both BIND views by itself. Use view-specific `rndc zonestatus` and
External-TSIG queries from an authorized PVE path for reconciliation; use an
external vantage to independently verify public-client view selection. No DNS
or router configuration was changed during this read-only inspection.

### Approved DNS retirements (October 14, 2026)

Following explicit operator approval, the legacy `database.intelisis.com.ar`
PTR was removed from the External `101.121.138.in-addr.arpa` zone. The forward
name was already absent from both Intelisis views; the active database name
remains `db1.intelisis.com.ar` on the TIC endpoint.

The obsolete Aero records were removed from the applicable Aero views:

- Internal: `services.aero.com.ar` and `fileserver.aero.com.ar` A records,
  plus `owncloud.aero.com.ar` and `wiki.aero.com.ar` CNAMEs.
- External: `owncloud.aero.com.ar` and `wiki.aero.com.ar` CNAMEs.
- `mantis.aero.com.ar` and `gestion.aero.com.ar` had already been absent and
  were rechecked; neither was recreated.

All seven names (`database.intelisis.com.ar`, `services.aero.com.ar`,
`fileserver.aero.com.ar`, `owncloud.aero.com.ar`, `wiki.aero.com.ar`,
`mantis.aero.com.ar`, and `gestion.aero.com.ar`) returned authoritative
NXDOMAIN in both views on both DNS authorities. The External checks used the
scoped TSIG identity. Aero Internal and External serials are both
`2026101401`; reverse zone `101.121.138.in-addr.arpa` is `2026101401`.
Primary and secondary serials match. Pre-change zone backups are retained on
primary CT `25100` in `/root/dns-cleanup-20261014T1722Z/`.

No router or DNS configuration was changed during the routing/ownership
follow-up below.

### Routing and ownership follow-up (October 14, 2026)

Authenticated read-only API queries covered address assignments, exact host
routes, destination NAT, and relevant ARP entries on all four CORE routers.
Current PVE cluster configuration and guest state were also checked where the
target was expected to reside.

- **PBX (`138.121.100.3`):** No address assignment, host route, or destination
  NAT for the public address was found on the four CORE routers. Centro PBX
  VM `26006` is running at `192.168.26.6`; its configured interface MAC
  matches the active Centro ARP entry. The public route/firewall owner remains
  unknown. There is no External PTR.
- **PMS (`138.121.101.7` / `192.168.25.152`):** No public address assignment,
  host route, or destination NAT was found on the four CORE routers. Lujan
  ARP for `192.168.25.152` is `failed`, and no guest config containing that
  address was found in the audited Lujan or Centro PVE clusters. A host outside
  those clusters or a non-PVE service remains possible; ownership is not
  established. The existing DNS A/PTR records were left unchanged.
- **Polodesalud apex (`138.121.101.242`):** The active `/32` route is present
  on Lujan via `192.168.102.194` on running PPPoE-in session `backbone-16`.
  TIC, Centro, and Cordoba route this destination over their Lujan backhauls.
  No local address assignment or destination NAT was found. This confirms a
  routed path toward a downstream peer, not which service host or owner serves
  the apex.
- **Former Database endpoint (`138.121.101.4`):** At the time of the initial
  read-only audit, the old TCP `5432` NAT mapping was absent but the address
  remained assigned to the Lujan loopback and routed from TIC, Centro, and
  Cordoba. The subsequent approved cleanup removed that assignment and
  withdrew the dynamic `/32` route from all four CORE routers.

At the time of the read-only audit, DNS records for PBX, PMS, and Polodesalud
were preserved and no routing or firewall changes were made.

### Operator-approved cleanup (October 14, 2026)

After the audit, the operator approved and the following changes were applied:

- Retired PMS: removed `pms.polodesalud.com.ar` A records from both Internal
  and External views and removed its External PTR. The primary zones validate,
  and the secondary has matching serials.
- Restricted PBX to Internal: removed the External
  `pbx.aero.com.ar -> 138.121.100.3` A record while retaining its Internal
  `pbx.aero.com.ar -> 192.168.26.6` A record. No PBX destination NAT was
  present on any of the four audited CORE routers.
- Retired `.101.4`: removed `138.121.101.4/32` from the Lujan loopback. Its
  local dynamic route and the learned routes on TIC, Centro, and Cordoba are
  absent. No NAT for the address or the deleted Database guest remains.
- Preserved Polodesalud: the operator confirmed the existing
  `polodesalud.com.ar` A record, `www` CNAME, and Lujan PPPoE route are correct;
  no DNS or routing changes were made for Polo.

The updated External serials are `aero.com.ar` `2026101402`,
`polodesalud.com.ar` `2026101104`, and
`101.121.138.in-addr.arpa` `2026101402`. Primary zone validation passed and
the secondary serials match. Pre-change zone copies are retained on CT `25100`
under `/root/dns-cleanup-pms-pbx-20261014T1915Z/`.

### Mantis endpoint recovery (October 13, 2026; historical)

The published `mantis.aero.com.ar` endpoint resolved to
`138.121.100.15`, but TCP `21150` timed out because its destination-NAT rule
was missing from `CORE-ROUTER-LUJAN`. The Mantis guest at `192.168.25.50`
was running Apache, MariaDB, and Postfix and returned HTTPS locally on port
`21150`. Restored the exact mapping `138.121.100.15:21150` to
`192.168.25.50:21150`; external HTTPS then passed certificate verification,
redirected to `/login_page.php`, and returned HTTP `200`. The legacy
`138.121.100.7:443` rollback path was left unchanged.

After approval to publish both hostnames, expanded the Apache vhost and
Certbot SAN certificate to cover `mantis.aero.com.ar` and
`mantis.intelisis.com.ar`. The staging DNS-01 test passed before production
issuance, and the renewal hook now checks both names before reloading Apache.
Published split-view A records for `mantis.intelisis.com.ar`: Internal
`192.168.25.50` (TTL 38400) and External `138.121.100.15` (TTL 300). Both
authoritative servers returned the matching answers in both views, with
External SOA serial `2026101309`. HTTPS using normal DNS resolution returned
HTTP `200` with successful certificate verification for both names.

### CRM and Database canonical names (October 13, 2026)

After the operator approved both names subject to certificate validation, the
CRM at `138.121.100.4` was configured with a separate
`gestion.intelisis.com.ar` certificate and Apache vhost. A scoped RFC2136 key
can change only TXT at
`_acme-challenge.gestion.intelisis.com.ar`; the Internal view excludes that
identity. The staging challenge and production issuance both succeeded. HTTPS
to `/usuarios/iniciar_sesion` returned HTTP `200` with TLS verification `0`,
and HTTP redirects to the HTTPS canonical hostname. The existing Aero
certificate/vhosts, CRM application configuration, and NAT were left intact.
Automatic DNS-01 renewal is configured with a root-only credential and a
deploy hook that verifies the hostname and Apache configuration before reload.

PostgreSQL at `138.121.101.4:5432` presented a trusted certificate for
`database.intelisis.com.ar` with hostname verification successful. Published
External A records at TTL 300:

- `gestion.intelisis.com.ar` -> CNAME `tic.intelisis.com.ar` -> `138.121.101.15`
- `database.intelisis.com.ar` -> `138.121.101.4`

Gestion is now a CNAME to the TIC router identity in both views;
`gestion.aero.com.ar` was removed from Internal and External DNS and returns
authoritative NXDOMAIN on both servers. Cloudflare and Google Public DNS also
returned NXDOMAIN during final verification. Aero apex and its `www`/`public`
aliases remain on Lujan. Both authorities were verified.
The External Intelisis SOA serial after the latest update is `2026101323`.
Cloudflare DNS still returned its pre-publication cached
negative answer for the CRM name during verification; its cached negative TTL
was approximately 10 hours 30 minutes. This is resolver cache state, not an
authoritative DNS or service failure.

### Pro3d zone retirement

After operator approval on October 13, `pro3d.com.ar` was removed from both
Internal and External BIND views on primary CT `25100` and secondary CT
`26100`. Its old zone serial was `2026101102` in both views. The External NS
and A records in the retired zone had pointed to `ns1.pro3d.com.ar`
(`138.121.100.1`) and `ns2.pro3d.com.ar` (`138.121.102.1`), but the `.com.ar`
parent delegates the domain to `launch1.spaceship.net` and
`launch2.spaceship.net`. Both delegated servers returned `REFUSED`; public
resolvers returned `SERVFAIL` before and after the local retirement.

The Internal zone, including its MX, mail aliases, and groupware record, was
also removed by operator instruction. Mailcow's domain configuration was not
changed. The active reconciliation ledger excludes the retired pro3d zone and its
public apex address.

### Edge-router A records

On October 13, the External A records for `lujan.intelisis.com.ar`,
`tic.intelisis.com.ar`, `centro.intelisis.com.ar`, and
`cordoba.intelisis.com.ar` were reconciled with the corresponding CORE router
public loopback assignments:

| Name | External address | Router |
| --- | --- | --- |
| `lujan.intelisis.com.ar` | `138.121.100.15` | `CORE-ROUTER-LUJAN` |
| `tic.intelisis.com.ar` | `138.121.101.15` | `CORE-ROUTER-TIC` |
| `centro.intelisis.com.ar` | `138.121.102.15` | `CORE-ROUTER-CENTRO` |
| `cordoba.intelisis.com.ar` | `45.238.8.15` | `CORE-ROUTER-CORDOBA` |

### Mantis TIC cutover and router-port reconciliation (October 14, 2026)

Read-only queries to both authoritative DNS servers and both public DNS
addresses returned `mantis.intelisis.com.ar CNAME tic.intelisis.com.ar`;
the TIC target resolves to `10.8.0.61` internally and
`138.121.101.15` externally. Internal and External `intelisis.com.ar` SOA
serials are both `2026101402` on the primary and secondary.

The live RouterOS NAT audit found TIC rules for `20502` to CT `27050`
(`192.168.27.50:443`) and `20503` to `192.168.27.50:22` on both the internal
and public TIC addresses. No Mantis NAT rule was found on Lujan, including no
legacy `21150` or `.100.7:443` forwarding. On October 16, public TCP
connectivity succeeded from this workstation on both ports; HTTPS certificate
validation passed and the server redirected to its login page, while SSH
returned an OpenSSH banner. A subsequent authenticated web login using locally
stored credentials reached `/my_view_page.php` with TLS verification enabled.
No issue or customer records were read or changed. The operator confirms all
ingress access control is enforced by the external firewall.

On October 16, authenticated RouterOS API checks verified SSH `28022`, Winbox
`28291`, API `28728`, and API-SSL `28729` on all 199 reachable routers in the
214-router inventory, including all six CORE routers and four CORE switches.
Fifteen routers remain unverified because their API connections failed; no
management-port changes were made to those devices. `PDS-Vistalba` required
its existing `Router access` input rule to be updated to allow SSH `28022`;
the rule's scope was preserved and TCP `22` was not changed. TIC has no
API-SSL certificate configured, so `28729` is configured but TLS service
usability remains unverified.

The three newly added addresses were verified as `/32` assignments on their
respective router loopback interfaces. This DNS reconciliation does not
inventory or change destination-NAT services on those addresses.

### Shared Aero and Intelisis apexes (operator decision, October 14, 2026)

The approved split-view targets are:

| Record | Internal view | External view |
| --- | --- | --- |
| `aero.com.ar` | A `10.8.0.21` | A `138.121.100.4` |
| `intelisis.com.ar` | A `10.8.0.21` | A `138.121.100.4` |
| `www.aero.com.ar` | CNAME to `aero.com.ar` | CNAME to `aero.com.ar` |
| `public.aero.com.ar` | CNAME to `aero.com.ar` | CNAME to `aero.com.ar` |
| `lujan.intelisis.com.ar` | A `10.8.0.21` (unchanged) | A `138.121.100.15` (unchanged) |

The apexes remain A records; do not convert either zone apex to a CNAME.
`www` and `public` alias the Aero apex, and Lujan's router records remain
unchanged.

The approved state was published and verified October 14 on both
authoritative servers. Internal apex A records are `10.8.0.21`, External
apex A records are `138.121.100.4`, and both aliases are CNAMEs to
`aero.com.ar`. `lujan.intelisis.com.ar` remains `10.8.0.21` Internal and
`138.121.100.15` External. Current `aero.com.ar` serials are `2026101401` in
both views; `intelisis.com.ar` remains Internal `2026101403` and External
`2026101414`. The secondary serves the updated Internal
`intelisis.com.ar` serial, and the SOA inspection confirms synchronization.

The prior Internal `intelisis.com.ar` A pointed to deleted Lujan CT `25020`.
It was changed to `10.8.0.21` on primary CT `25100`, validated and reloaded;
the secondary received the update. A root-only backup is retained on the
primary at `/root/intelisis-internal-apex-20261014T1537Z.hosts`.

Read-only RouterOS inspection found Lujan TCP `80,443` destination NAT to
`192.168.27.20` for both public apex address `138.121.100.4` and internal
router address `10.8.0.21`. TIC Gestion CT `27020` is running with that
address. No NAT rules were changed. The customer-port audit found 95 rules
overlapping `10000-10500`: 53 enabled and 42 disabled. Enabled mappings cover
265 ports; enabled and disabled rules cover 465 distinct ports through
`10474`, with no rule for `10145-10149`, `10235-10239`, or `10475-10500`.
These gaps and disabled customer mappings remain untouched pending owner/client
review.

## Disposition summary (October 12 router audit; DNS status updated October 16)

| Public address | Primary DNS identity or role | Live router finding | Disposition |
| --- | --- | --- | --- |
| `138.121.100.1` | Primary authoritative DNS | TCP/UDP 53 to `192.168.25.100` | Dedicated exception |
| `138.121.100.2` | `gps.intelisis.com.ar` (compatibility alias: `gps.aero.com.ar`) | Eight GPS client-port NAT mappings plus SSH `20083` -> `.25.8:22`; dedicated-key SSH login passed; unused TCP `8080` forward removed October 16 | Retain dedicated public IP and required client ports; protocol-level ingestion accepted by operator confirmation |
| `138.121.100.3` | PBX is Internal-only; no External A | Centro PBX VM `26006` is running at `.26.6`; no public assignment, route, or NAT on audited CORE routers | Preserve Internal-only; do not add External DNS or NAT |
| `138.121.100.4` | `aero.com.ar`, `intelisis.com.ar` | TCP 80/443 to TIC Gestion `192.168.27.20`; customer ranges `10000-10474` | Preserve; candidate shared standard-port web proxy after validation; customer mappings pending owner review |
| `138.121.100.5` | Multi-tenant production Mailcow | Mail and HTTPS ports to `192.168.25.40` | Preserve existing service/IP; canonical mail host is `mail.intelisis.com.ar` |
| `138.121.100.6` | `iot.intelisis.com.ar` External A/PTR; Internal A remains `192.168.25.7` | TCP 80 -> guest 1880; HTTPS 443, MQTT TLS 8883, and SSH high port 20073 verified | Forced production renewal, DNS-01 grant, deployment, and HTTPS/MQTT restart verification passed October 16; public SSH 8922 has been retired |
| `138.121.100.7` | Prestoprenda public endpoint; DNS externally administered | Lujan assignment and TCP 22/80/443 NAT to `192.168.25.9` | Retain its own public IP; no Internal DNS publication |
| `138.121.100.8` | `ceis.polodesalud.com.ar` External A/PTR; Internal A remains `192.168.25.151` | TCP 80/443 only are forwarded; HTTPS certificate is valid; operator confirms CEIS remains operational | Published October 15; all additional CEIS forwards were removed October 16 |
| `138.121.100.15` | WEB and Lujan router A records; Mantis now targets TIC | WEB 20602 to `.25.60:443` and 20603 to `.25.60:22`; no Mantis NAT observed | Active WEB endpoint; no Mantis forwarding |
| `138.121.101.2` | No local External A/PTR observed; not the current Prestoprenda endpoint | No current Lujan address assignment, route, or NAT observed | Retired from the current service path; do not reassign without separate allocation confirmation |
| `138.121.101.3` | No External A or PTR; former IoT endpoint | No assignment, `/32` route, or NAT on four audited CORE routers; External A/PTR now use `.100.6` | Retired as the IoT endpoint; confirm allocation before reuse. The private admin SSH rule is active at `.100.6:20073` -> `192.168.25.7:8922` using the existing `iot.intelisis.com.ar` DNS identity; the old public `8922` SSH forward has been removed while MQTT on `8883` remains enabled. |
| `138.121.101.4` | No A or PTR; legacy Database DNS retired October 14 | Address removed from Lujan loopback; `/32` withdrawn from all four CORE routers; no NAT | Retired; do not reuse without provider-allocation confirmation |
| `138.121.101.6` | No External A or PTR; former CEIS endpoint | No assignment, `/32` route, or NAT on four audited CORE routers; External A/PTR now use `.100.8` | Retired as the CEIS endpoint; confirm allocation before reuse |
| `138.121.101.7` | PMS retired; no A or PTR | No assignment, route, or NAT on the audited CORE routers | Keep retired; do not republish or reuse without separate review |
| `138.121.101.8` | `development.intelisis.com.ar` | Only TCP 20022 to SSH on `192.168.27.15` | Private-use administration confirmed; preserve the current path until a verified TIC site-router high-port replacement is accepted. Retire `.101.8` only after separate approval. |
| `138.121.101.242` | `polodesalud.com.ar` apex | Routed through Lujan PPPoE-in `backbone-16` via `.102.194`; no local assignment or NAT | External customer-owned IP; preserve address, DNS, and route |
| `138.121.102.1` | Secondary authoritative DNS | TCP/UDP 53 to `192.168.26.100` | Dedicated exception |
| `138.121.102.6` | No External A or PTR; former Projects endpoint | Broad destination NAT to deprecated, powered-off guest `192.168.26.10` remains unchanged | Projects DNS retired from all managed views October 16; do not republish or treat the address as available |
| `138.121.101.15` | `tic.intelisis.com.ar` | Public loopback assignment verified; NAT service inventory is out of scope | Dedicated router identity |
| `138.121.102.15` | `centro.intelisis.com.ar` | Public loopback assignment verified; NAT service inventory is out of scope | Dedicated router identity |
| `45.238.8.15` | `cordoba.intelisis.com.ar` | Public loopback assignment verified; NAT service inventory is out of scope | Dedicated router identity |

The October 15 target keeps the site `.15` addresses for private GUI/SSH and
other approved high-port access, not as a replacement for public-standard web
ingress. Use existing `138.121.100.4` as the shared `80`/`443` proxy candidate
only after CRM routing and proxy behavior are validated. GPS keeps its own IP;
CEIS now uses `.100.8` and remains on its dedicated IP until application
acceptance and a later proxy cutover; IoT uses `.100.6` with firmware HTTP and
HTTPS/MQTT TLS and high-port SSH verified. GPS also uses a verified
high-port administrative SSH path without changing its public client ports.
Prestoprenda remains externally administered with no Internal DNS publication;
its external path is accepted as verified by the operator. Ollama is
Internal-only and has no public DNS or router exposure. The customer-owned
Polodesalud address remains unchanged. The IoT and CEIS External A records were
published first; their PTRs were moved to
`.100.6` and `.100.8` on October 15 after separate approval. Internal IoT DNS
remains `.25.7`; its NAT is documented below.

## Alias and dependency findings

- All `autoconfig`, `autodiscover`, `imap`, and `smtp` aliases resolve through
  the dedicated production mail identities on `138.121.100.5`.
- Operator direction October 15: retain the multi-tenant Mailcow service on
  its existing IP, use `mail.intelisis.com.ar` as the canonical A-record host,
  and make compatible mail service hostnames across the hosted domains CNAMEs
  to it. Preserve each domain apex's MX/TXT records; point MX directly at the
  canonical mail host rather than making a domain apex a CNAME.
- `public.aero.com.ar` and `www.aero.com.ar` depend on the shared
  `aero.com.ar` apex at `138.121.100.4`. `gestion.aero.com.ar` is retired.
- `www.polodesalud.com.ar` and `www.pro3d.com.ar` depend on their respective
  apex addresses.
- `services.aero.com.ar`, `fileserver.aero.com.ar`, `owncloud.aero.com.ar`,
  and `wiki.aero.com.ar` were removed from their applicable views on October
  14 and return authoritative NXDOMAIN in both views on both authorities.
- `polodesalud.com.ar` remains A `138.121.101.242` in both views and
  `www.polodesalud.com.ar` remains a CNAME to the apex. The operator confirmed
  the active `/32` route through Lujan PPPoE-in `backbone-16` via
  `192.168.102.194` is correct; no further change is required. Its MX points
  to `mail.intelisis.com.ar`.
- `pms.polodesalud.com.ar` was retired: it has no A record in either view and
  no External PTR. The former internal target `192.168.25.152` had failed ARP,
  with no guest config found in the audited Lujan or Centro PVE clusters.
- The former `mantis.aero.com.ar` and `gestion.aero.com.ar` names both return
  authoritative NXDOMAIN in Internal and External views on both authorities;
  Mantis's current canonical name is the TIC CNAME.
- `pbx.aero.com.ar` is A `192.168.26.6` in Internal and absent from External.
  Centro PBX VM `26006` is running and its configured MAC matches the active
  ARP entry. No PBX destination NAT exists on the four audited CORE routers.
- `web.intelisis.com.ar` resolves externally to `138.121.100.15` and internally
  to Lujan router `10.8.0.21`. Both router views forward TCP `20602` to
  `192.168.25.60:443` and TCP `20603` to `192.168.25.60:22`; source policy is
  owned by the external firewall. HTTPS is served by the replacement WEB VM.
- `138.121.101.2` has no A or PTR in the inspected zones and no current Lujan
  address assignment, route, or NAT. Prestoprenda's active endpoint is
  `138.121.100.7`; its DNS is externally administered and the operator
  confirmed its external service path is verified. Do not add Internal DNS
  publication.
- IoT's public service identity `iot.intelisis.com.ar` resolves externally and
  in reverse DNS to `138.121.100.6`; its Internal A remains `192.168.25.7`.
  The former `.101.3` address has no A, PTR, assignment, route, or NAT. Public
  TCP `80` maps to guest `1880`, and the effective firmware URL is
  `http://iot.intelisis.com.ar/endpoint/firmware`; a capped public artifact GET
  returned HTTP 200. HTTPS `443` and MQTT TLS `8883` present the valid IoT
  certificate through January 13, 2027. The fail-closed heartbeat-auth fix is
  deployed; unauthenticated command, admin, and heartbeat probes returned 401.
  The dedicated IoT-local Home Assistant app `local_iot_certbot_dns` is
  installed, started in production mode, and configured to check renewals daily
  using DNS-01/RFC2136. On October 16, the operator approved a forced
  production renewal. Certbot issued the replacement through the narrowly
  scoped challenge grant; the protected deploy hook installed it to `/ssl`
  and requested Home Assistant and Mosquitto restarts. Both restart requests
  succeeded. The renewed certificate fingerprint matches the deployed
  certificate and the live HTTPS and MQTT certificates. Public HTTPS returned
  HTTP 200; MQTT TLS hostname and chain verification passed. The External
  `intelisis.com.ar` SOA serial is `2026101522` on both authorities, and public
  resolvers show no remaining challenge TXT. A prior staging dry-run against
  the production lineage failed because the staging ACME server returned a
  deactivated authorization with an already-valid challenge; the approved real
  production renewal then completed successfully. On October 16, 2026, the
  dedicated SSH key authenticated through both the existing `.100.6:8922`
  path and the new `.100.6:20073` -> guest `8922` path. The external firewall
  owner confirmed the source policy. Both paths use the existing
  `iot.intelisis.com.ar` DNS identity; do not add a separate administrative
  hostname or change service DNS. After successful acceptance, the public
  `8922` SSH forward was removed while MQTT on `8883` remained enabled. No
  RouterOS source-address restriction is planned.

## Resulting migration order

1. Keep authoritative DNS, production mail, and PBX outside shared workload
   publication.
2. Do not alter any apex address until its aliases, certificates, hosting, and
   rollback are handled as one dedicated change.
3. Pilot WEB endpoint `160` under the operator-approved
   `public_https_external_firewall` policy; keep Nginx UI authentication
   mandatory and do not expose its loopback port `9000`.
4. Evaluate Mantis next because it has a simple TCP 80/443 mapping and a known
   Lujan destination. On October 12, 2026, its active Certbot lineage was
   migrated from Apache HTTP-01 to RFC2136 DNS-01 with an exact
   `_acme-challenge.mantis.aero.com.ar TXT` grant. The 120-second staging
   renewal and Apache deployment hook passed, challenge TXT cleanup was
   verified through both public resolvers, and the redundant hourly `acme.sh`
   cron entry was disabled while retaining its recovery files. Certificate
   renewal therefore no longer requires public TCP 80.
5. Retain GPS on its own public IP and client ports. CEIS now uses `.100.8`;
   only TCP `80`/`443` are forwarded; all additional CEIS forwards were
   removed as unused. Its later planned shared reverse-proxy web cutover is a
   separate decision. Do not activate or migrate Projects while
   it is powered off and unresolved.
6. Move Development's private SSH path to the TIC site-router high-port
   endpoint only after target/listener/access-policy verification. IoT's
   production Certbot app, scoped DNS-01/RFC2136 grant, production issuance,
   deployment, certificate verification, and high-port SSH path are complete;
   its retired public `8922` forward remains closed. PMS and `.101.4` are
   retired; preserve the customer-owned Polodesalud IP and route.

No address is considered available solely because a forward or reverse record
is absent.

## Historical Mantis DNS and client ports (October 13, 2026)

The later client-access change supersedes the historical Mantis A-record and
backend-port observations above. `mantis.intelisis.com.ar` is a CNAME to
`lujan.intelisis.com.ar` in both DNS views. The target resolves internally to
`10.8.0.21` and externally to `138.121.100.15`; the Internal and External
SOA serials at that snapshot were `2026101307` and `2026101319`,
respectively. The External zone then had 26 A records and 20 CNAME records;
the approved October 14 cleanup reduced the current CNAME count to 18.

Lujan CT `25050` remains the active production source at `192.168.25.50`.
Apache listens on ports 80/443 and redirects HTTP to HTTPS. Both router
`:20502` endpoints forward to guest port 443, and both `:20503` endpoints
forward to guest port 22; `20501` is unused. Legacy public `:21150` and
`.100.7:443` HTTPS compatibility routes remain pointed at guest port 443.
`mantis.aero.com.ar` is retired, the active certificate identity is
`mantis.intelisis.com.ar`, and the TIC migration was then paused. Pre-change
zone backups are under `/root/mantis-cname-cutover-20261013` on primary CT
`25100`. The October 14 TIC cutover supersedes this status; no Lujan Mantis
forwarding remains in the current router audit.
