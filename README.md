# DNS_ENVIRONMENT

Updated: Dec 21, 2026

**DNS infrastructure, authoritative zone reconciliation, and operational audit platform** for BIND DNS services, zone replication, and split-view publication across network and cluster boundaries.

Core system: Authoritative and recursive DNS infrastructure and zone reconciliation system
Domain: Network naming services, DNS infrastructure, and IP reconciliation
Core runtime: BIND 9 on four Debian 13 guests (CTs 25100, 26100, 27100 and 24100) with Python inspection and reconciliation tooling
Operational placement: Proxmox VE cluster hosts (Lujan CT 25100, Centro CT 26100, TIC CT 27100 and Cordoba CT 24100), core edge routers, and public DNS interfaces
Primary transport: DNS protocol (UDP/TCP 53), TSIG AXFR/IXFR, and SSH
Supporting components: Zone reconciliation models, validation tooling, inspection probes, migration checklists, and operational documentation

This project exists to deliver managed authoritative and recursive DNS infrastructure and zone reconciliation; inspection probes, inventory data, and migration helpers are supporting mechanisms and do not define the project identity.

## Scope

On November 7, 2026, the existing Network Manager TIC CT `27030` migrated to
`netmgr-tic.intelisis.com.ar` (Internal A `10.8.0.61`, TTL `300`). Its HTTPS
and SSH use internal high ports `20302` and `20303`; the new name is absent
from the External view. The generic `netmgr.intelisis.com.ar` was removed
from both views and authoritative NXDOMAIN verified on both servers.
The primary/secondary serials match: Internal `2026110704`, External
`2026110701`. Only the exact External TXT grant for
`_acme-challenge.netmgr-tic.intelisis.com.ar.` remains for the existing
`network-manager-web-acme` identity. Production TLS issuance and renewal
dry run passed; see the [application deployment record](../NETWORK_MANAGER/doc/LXC_DEPLOYMENT.md).
Use site-qualified `netmgr-<site>` identities for instances, not a shared
generic hostname. No other site's instance or DNS name was provisioned.

## PVE-00-EXT static management address (November 9, 2026)

The Internal-only A record `pve-00-ext.intelisis.com.ar` changed from
`192.168.15.10` to `192.168.15.205`; its TTL remains `38400`. Primary CT
`25100` on `pve-upr-3-luj` loaded Internal serial `2026110901` at
`22:18:34 UTC`; secondary CT `26100` on `pve-upr-3-cen` loaded the same serial
at `22:18:48 UTC`. Direct authoritative queries to both servers returned the
new address. The External zone, BIND configuration, and PTR records were not
changed. The protected pre-change zone and configuration backup is
`/root/pve-00-ext-dns-prechange-20261109T221641Z/` on CT `25100`.

At verification, the recursive resolver at `10.8.0.61` still returned the
cached old address with about 10 hours 34 minutes of TTL remaining. No cache
invalidation was performed. The PVE inventory-scoped SSH helper therefore
continues to reject the canonical hostname until that stale answer expires or
is separately cleared; the static IP and pinned SSH host key remain usable.

## Media provider internal identity (November 9, 2026)

`media-provider.intelisis.com.ar` is an Internal-only A record to Córdoba
CORE `10.8.0.51`, TTL `300`, introduced at Internal serial `2026110902`.
Existing router ports `22312` and `22313` forward to CT15231
`192.168.15.231` ports `8080` (HTTPS) and `22` (SSH), respectively.
The guest now uses static management addressing. No External A, PTR or
public NAT was added; production/test `media-relay` identities are unchanged.

The dedicated `media-provider-acme` HMAC-SHA256 identity is excluded from
the Internal view and may update only External TXT at
`_acme-challenge.media-provider.intelisis.com.ar.`. Own-name TXT add/delete
succeeded; own-name A and sibling TXT updates were rejected with `REFUSED`.
The guest's root-only credential is
`/etc/letsencrypt/rfc2136/media-provider.ini`; no secret is recorded here.
Staging validation and production issuance succeeded. The primary's protected
configuration/zone backup is `/root/media-provider-dns-prechange-20261109/`.
See the [Media Relay operations record](../../STREAMING/MEDIA_RELAY/doc/OPERATIONS.md).

- Maintain one writable primary and three authoritative BIND 9 secondaries across the four sites (`ns1` in Lujan, `ns2` in Centro, `ns3` in TIC and `ns4` in Cordoba).
- Manage split-view policy (Internal view for RFC1918 and internal networks; External view for public authoritative domains).
- Reconcile authoritative forward and reverse records against live edge router address and destination-NAT state.
- Inspect and monitor live zone serial synchronization, TSIG authenticated replication, and query consistency across views.
- Provide a clean migration path and approval boundaries for public IP reorganization and DNS cutovers.

On October 22, 2026, four exact-scope External RFC2136 grants were provisioned
for NETWORK_MANAGER router certificate challenges. The identities are limited
to TXT updates at their respective `_acme-challenge` owners. Subsequent
staging issuance for all four profiles cleaned up the temporary challenge
records; the primary and secondary External zone serials match at
`2026101748`. See the
[router grant operation record](doc/NETWORK_MANAGER_ROUTER_DNS_GRANTS_2026-10-22.md).

On October 23, 2026, an operator-approved External grant was provisioned for
the WEB proxy certificate challenge. Its dedicated identity is limited to TXT
at `_acme-challenge.web-proxy.intelisis.com.ar.`. The temporary exact-owner
TXT test was removed, sibling-owner TXT was refused, and primary/secondary
serials match at `2026102211`. The key remains on the DNS primary; no WEB
credential handoff or certificate issuance has occurred. See the
[WEB proxy grant operation record](doc/WEB_PROXY_DNS_GRANT_2026-10-23.md).

The Database DNS/TLS cutover and Mantis TIC CNAME cutover are live and
reconciled with the current service state. Database internal-client acceptance
passed; external route reachability remains waived and unverified. Mantis
resolves to TIC in both views, with its client forwarding active on TIC and no
Mantis forwarding found on Lujan. October 16 checks from this workstation
reached its HTTPS login redirect and SSH banner; a subsequent authenticated
web login reached the dashboard with TLS verification enabled. No issue or
customer records were read or changed. The operator confirms ingress access
control is enforced by the CORE routers' RouterOS `/ip firewall filter`
rules; there is no separate external firewall appliance. The completed
and pending work is documented in
[`config/tic_workload_dns_cutover_plan.yaml`](config/tic_workload_dns_cutover_plan.yaml).
Database service lifecycle and PostgreSQL migration planning are owned by
[DB_ENVIRONMENT](../../SERVICES/DB/README.md); this project retains ownership
of the DNS records, DNS/TLS cutover state, and authoritative verification.
The shared Aero and Intelisis apexes now match their approved split-view
targets and were verified on both authorities. Lujan TCP `80,443` forwarding
targets TIC Gestion CT `27020`; unassigned/disabled customer-port mappings
remain unchanged pending owner review.
The approved October 14 cleanup retired the legacy `database` PTR and the
obsolete `services`, `fileserver`, `owncloud`, and `wiki` Aero records.
`mantis.aero.com.ar` and `gestion.aero.com.ar` remain absent. Authoritative
NXDOMAIN was verified for these names in both views on both DNS authorities.
On October 16, the deprecated `groupware.aero.com.ar` Internal A record was
removed and authoritative NXDOMAIN verified on both Internal authorities at
SOA `2026101601`. Public resolvers already returned NXDOMAIN, so the External
zone was left unchanged. The production Mailcow identity
`mail.aero.com.ar` still resolves to the approved mail service in both views;
the guest at `192.168.25.40` was not changed.
The currently published production database identity remains
`db1.intelisis.com.ar`; on October 17, the operator selected future names
`db-tic.intelisis.com.ar` for existing TIC VM 27025 and
`db-cor.intelisis.com.ar` for existing Córdoba VM 24025. These names have not
been published or applied to guest hostnames. DNS, certificate, database-role,
and application-client transitions are pending a sequenced plan. The old
`138.121.101.4` assignment and its dynamic `/32` route have now been removed
from all four CORE routers; no old `5432` NAT mapping remains. PMS records were
removed from both DNS views and its External PTR was deleted. PBX now has only
its Internal A record (`192.168.26.6`); no External A or CORE destination NAT
remains. Polodesalud's existing apex and PPPoE route were confirmed correct by
the operator and left unchanged. The detailed actions and verified zone
serials are recorded in
[`doc/EXTERNAL_DNS_SERVICE_RECONCILIATION.md`](doc/EXTERNAL_DNS_SERVICE_RECONCILIATION.md).

On October 15, the External A record for `iot.intelisis.com.ar` was published
at `138.121.100.6`, and `ceis.polodesalud.com.ar` was published at
`138.121.100.8`. IoT firmware HTTP and HTTPS/MQTT TLS endpoints are now
verified. On October 16, the operator approved a forced production renewal.
The dedicated IoT-local Home Assistant Certbot app renewed the certificate
through DNS-01/RFC2136, deployed it to Home Assistant OS `/ssl`, and restarted
Home Assistant and Mosquitto. The new certificate fingerprint matches the
deployed files and the certificates served by public HTTPS and MQTT TLS;
hostname and chain checks passed, HTTPS returned 200, and both public DNS
resolvers show no remaining challenge TXT record. The External
`intelisis.com.ar` SOA serial is `2026101522` on both authorities. The staging
dry-run issue against the production lineage did not recur during the real
production renewal. The dedicated IoT administrative SSH path on TCP `20073` is also verified;
the retired public TCP `8922` SSH forward remains closed while MQTT `8883`
stays enabled. Keep the HTTP-01 add-on stopped. CEIS remains operational and
its public destination-NAT rule is limited to TCP `80`/`443`; unused TCP
`12321`/`12323` and UDP `12321` are not published.
Internal IoT DNS remains `192.168.25.7`; its External PTR now matches `.100.6`,
and the former `.101.3` PTR was removed.

On October 16, GPS administration was moved to the high-port path
`138.121.100.2:20083` -> `192.168.25.8:22`; the dedicated environment key
authenticated successfully. GPS remains on its own public IP and client ports.
Ollama is a test service published only in Internal DNS as
`ollama.intelisis.com.ar` -> `192.168.27.10`; public DNS remains NXDOMAIN and
no public Ollama address, route, or NAT is configured. Prestoprenda remains
customer-DNS-owned; the operator confirmed its external path is already
verified, so no Internal record or local DNS cutover is pending.

On October 16, the operator directed retirement of
`projects.intelisis.com.ar` from all managed DNS views. Its Internal and
External A records and External PTR were removed and the updated zones
replicated to both authorities. The Projects guest remains deprecated and
powered off; its router assignment and broad destination NAT were not changed
by this DNS-scoped action. Do not republish the name or treat the address as
available.

S3 DNS analysis and any cutover are deferred until the currently ongoing load
balancer deployment is complete. That deployment is external to this project’s
scope; retain the current S3 DNS state until a later, separately scoped review.

The read-only reconciliation of the workload high-port scheme, DNS answers,
live NAT rules, and six CORE router management services is documented in
[`doc/HIGH_PORTS_RECONCILIATION_2026-10-16.md`](doc/HIGH_PORTS_RECONCILIATION_2026-10-16.md).
It distinguishes active mappings from registry plans and records the
outstanding DNS, allocation-policy, and router-service discrepancies.

## Architecture & Topology

### Intelisis DNS audit (December 21, 2026)

Read-only PVE and BIND checks identified CT `25100` as the primary and
CTs `26100`, `27100` and `24100` as secondaries. All four were running on
their documented hosts. Their Internal `intelisis.com.ar` serials matched at
`2026122105`, and their External serials at `2026122106`. Matching serials
alone do not prove complete zone equality. Signed External AXFR from the
primary succeeded from both TIC and Cordoba; Centro and Internal transfers
were not independently exercised.

All four private guest addresses returned authoritative Internal answers
over TCP and UDP. The Internal NS set contains only `ns1` and `ns2`;
at the initial audit all four returned `ns3` A `10.8.0.11`, TTL 300. The parent
delegates `ns1` through `ns4` with glue `138.121.100.1`, `138.121.102.1`,
`138.121.101.1` and `45.238.8.1`, respectively. Signed External queries
to the primary, TIC and Cordoba returned those four child NS and A records.
Direct public-IP queries from this workstation selected the Internal view;
they do not establish Internet-origin reachability or the public view.

TIC's CORE owns `10.8.0.61`. Its enabled TCP `21002` NAT reaches
`192.168.27.100:10000`, and the trusted Webmin endpoint returned HTTP 200.
Its public DNS TCP/UDP 53 NAT reaches `192.168.27.100:53`, but queries to
`10.8.0.61:53` over both transports returned non-authoritative recursive
answers. The inspected TIC NAT rules did not provide a TCP/UDP 53 mapping
from `10.8.0.61` to the TIC DNS guest. All four CORE internal addresses
responded similarly as recursive resolvers and each router lists its local DNS
guest first. Subsequent fresh UDP and TCP client queries to `10.8.0.61`
were observed reaching `192.168.27.100` as UDP upstream queries from
`192.168.27.1`. This confirms the observed forwarding path, not which upstream
will serve every cached or failover query.

After operator approval, Internal `ns3` and `tic` A records were changed
from `10.8.0.11` to `10.8.0.61`, retaining TTL 300 and advancing the serial
to `2026122106`. All four authorities returned both records over TCP and UDP;
all four CORE resolvers returned the corrected `tic` address. Normal
`gestion.intelisis.com.ar:20202` HTTPS reached `10.8.0.61` with valid TLS and
HTTP 302. The login page returned HTTP 200; one subsequent redirected request
timed out, while immediate separate root and login requests returned 302 and
200. The timeout's cause was not established. No backup was created, as
directed.

The operator also approved correcting External `tic` A from
`138.121.102.15` to `138.121.101.15`, TTL 300. A scoped temporary update
grant enabled the signed dynamic update and was then removed; the zone
remained dynamic and unfrozen. All four servers loaded External serial
`2026122107`; signed queries verified the answer on Lujan, TIC and Cordoba.
Cloudflare, Google and Quad9 returned the corrected address. From
`pve-00-ext`, the corrected public target returned HTTPS 302 with valid TLS;
this is not an independent Internet-origin test. No backup was created.

At that checkpoint, Internal `s3-tic`, `balancer-tic` and `netmgr-tic` A
records resolved to `10.8.0.11`, and External `s3-tic` resolved to
`138.121.102.15`. They were not changed by the `tic` repair. At the documented
TIC internal address, the S3 and Network Manager HTTPS endpoints responded
with valid TLS, while the Balancer endpoint presented a certificate that did
not match its hostname.

Later on December 21, the operator approved correcting `s3-tic`: Internal A
is `10.8.0.61` and External A is `138.121.101.15`, both TTL 300. All four
Internal DNS servers returned the corrected Internal address; Cloudflare,
Google and Quad9 returned the corrected External address. The primary and
secondary External zones reached serial `2026122109`, and temporary update
grants were removed. The unrelated External `ctms` record briefly returned
`138.121.101.15` during synchronization and was restored to its prior live
value, `138.121.102.15`; all three public resolvers subsequently returned it.

On December 29, the operator approved changing Internal `netmgr-tic` and
`balancer-tic` A records from `10.8.0.11` to `10.8.0.61`, retaining TTL 300.
All four authorities returned both corrected records over UDP and TCP with
Internal serial `2026122114`. Signed External queries to the primary and TIC
returned NXDOMAIN for both names and `crm`, unchanged from the prior state.

The four COREs use the same local-first upstream structure and the same
TCP/UDP alias ring: `10.1.1.1` targets the local guest and `10.1.1.9` targets
the next site (Lujan, Centro, TIC, Cordoba, then Lujan). Guest-origin probes
confirmed both aliases and transports at every site. The operator approved
aligning DNS cache sizes: Lujan, Centro and TIC were changed from 2048 to
4096 KiB; Cordoba already had 4096 KiB. Readback confirmed all four.
TIC and Cordoba have explicit public DNS forward-accept rules;
Lujan and Centro do not have equivalent DNS-specific accept rules in the
inspected filter entries. Their overall firewall policies were not proven
equivalent.

### Four-site public authoritative DNS (November 13, 2026)

The operator changed the target to four public authoritative sites, retaining
Lujan as the only writable primary and Centro, TIC and Cordoba as secondaries.
Each public domain is to retain its own nameserver identities.

The `com.ar` parent delegates `intelisis.com.ar` and `aero.com.ar` to their
respective four nameserver identities. For Intelisis these are
`ns1.intelisis.com.ar` (`138.121.100.1`), `ns2.intelisis.com.ar`
(`138.121.102.1`), `ns3.intelisis.com.ar` (`138.121.101.1`) and
`ns4.intelisis.com.ar` (`45.238.8.1`), with a 7200-second parent TTL. The
operator elected to keep the Intelisis delegation active while provisioning. The
operator confirmed both new addresses are allocated and free; they have
since been assigned as `/32` loopbacks on their respective CORE routers.
External `ns3` and `ns4` A records, TTL 300, were added to the primary and
replicated to Centro at serial `2026111200`; Cloudflare returned both records.
The protected primary zone backup is
`/var/lib/bind/intelisis.com.ar.External.hosts.pre-four-public-ns-20261113T162134Z`.

**Both new public authorities are operational.** TIC and Cordoba now serve
the three External forward zones and all four existing External reverse zones
in a separate, non-recursive External view. Their four Internal zones and
local recursion ACLs were preserved. Dedicated HMAC-SHA256 identities,
`dns-tic-external-transfer` and `dns-cor-external-transfer`, select the
primary's External view and authorize signed transfers and notifications.
Each guest stores only its own new key at `/etc/bind/dns-public-transfer.key`,
`root:bind` mode `0640`. Existing primary update policies and Centro transfers
remain unchanged.

The three public child NS sets now contain their own `ns1` through `ns4`;
their External SOA serials are `2026111300` on all four servers. TIC is
`ns3` at `138.121.101.1` and Cordoba is `ns4` at `45.238.8.1` under each
domain. New A records use TTL 300; the NS RRsets retain TTL 38400.
Internal zone records, Internal NS sets, router/client resolver lists and
the existing reverse-zone NS sets were not changed.

Public native TCP and UDP 53 are destination-NATed to the respective
`192.168.27.100` and `192.168.24.100` guests, with narrowly scoped forward
accepts after existing blacklist rules. TIC NAT IDs are `*37/*38`, with
forward IDs `*38/*39`; Cordoba NAT IDs are `*6D/*6E`, with forward IDs
`*34/*35`. IDs belong to separate RouterOS menus. No high-port translation,
public recursion or public zone-transfer permission was introduced.

Both new public addresses returned authoritative UDP and TCP answers from
the development workstation; public recursion was refused, Internal-only
Ollama returned authoritative NXDOMAIN and unsigned AXFR was rejected.
Canonical full-record comparisons for all seven public zones matched signed
primary AXFRs on both new secondaries. Signed External NOTIFY was observed.
Google DNS-over-HTTPS independently reported upstream answers from both
`138.121.101.1` and `45.238.8.1`, with the current public SOA serial. Google
did not identify the upstream transport, so this does not independently
prove public TCP reachability from the wider Internet.

The operator reported adding `ns3/ns4` at NIC Argentina for
`polodesalud.com.ar`. The November 13, 2026, 17:31 UTC check had still found
only `ns1/ns2` at the parent. This was rechecked November 14, 2026, 18:30 UTC:
all five `com.ar` authoritative parent servers (`a.lactld.org`, `c.dns.ar`,
`d.dns.ar`, `e.dns.ar`, `f.dns.ar`) now return the four-name delegation and
matching in-bailiwick glue:

| Nameserver | Parent glue A |
| --- | --- |
| `ns1.polodesalud.com.ar` | `138.121.100.1` |
| `ns2.polodesalud.com.ar` | `138.121.102.1` |
| `ns3.polodesalud.com.ar` | `138.121.101.1` |
| `ns4.polodesalud.com.ar` | `45.238.8.1` |

All five parent SOA queries returned serial `2026111415`. Cloudflare,
Google Public DNS and Quad9 recursive queries also returned all four child
NS records and the child SOA. This confirms parent-side delegation and glue
are now published. On this RFC1918 workstation, a direct query to the public
addresses of the authorities can still select the Internal view, which has
only `ns1/ns2`; therefore those local-source answers are not evidence of
stale public child data. `dig +trace -4` showed the four-name parent referral,
then ended at Lujan's Internal view. Its trace output also reported it could
not resolve `ns3/ns4` despite the direct parent responses containing their
glue; rely on the direct authoritative parent queries and independent
recursive answers above for this check, not that split-view trace's final
child answer. External-vantage TCP reachability has still not been
independently proven. Preserve all existing public paths.
Backup/restore proof, real failure/recovery tests and the Internal-client
cutover remain separate readiness gates.

### CORE router DNS clients (November 13, 2026)

Each CORE router now lists its site's DNS address first, followed by the other
three sites:

| CORE router | Ordered `/ip dns servers` |
| --- | --- |
| Lujan | `192.168.25.100`, `192.168.26.100`, `192.168.27.100`, `192.168.24.100` |
| Centro | `192.168.26.100`, `192.168.25.100`, `192.168.27.100`, `192.168.24.100` |
| TIC | `192.168.27.100`, `192.168.25.100`, `192.168.26.100`, `192.168.24.100` |
| Cordoba | `192.168.24.100`, `192.168.25.100`, `192.168.26.100`, `192.168.27.100` |

Readback confirmed all four `dynamic-servers` values are empty;
`allow-remote-requests` remains enabled. Router-originated checks on each CORE
resolved Internal-only `ollama.intelisis.com.ar` to `192.168.27.10` and public
`example.com`. TIC/Cordoba retain their local recursion ACLs and additionally
allow only the routed CORE WireGuard `/32` source addresses
`192.168.247.12`, `.15`, `.16`, `.21`, `.25`, `.26`, `.51`, `.52`, `.61`,
`.62`, and `.65`. No other client subnet was opened.

Protected pre-change configurations:

- Primary BIND config: `/root/dns-four-public-prechange-20261113T162918Z/`.
- TIC guest config and monitor: `/root/dns-four-public-prechange-20261113T162933Z/`.
- Cordoba guest config and monitor: `/root/dns-four-public-prechange-20261113T162951Z/`.
- Primary public zones: `/root/dns-four-public-zones-20261113T163315Z/`.
- TIC router export: `before-four-site-dns-20261113T163109Z.rsc`.
- Cordoba router export: `before-four-site-dns-20261113T163121Z.rsc`.

Public rollback requires first coordinating parent and child NS removal and
waiting for applicable delegation/NS caches before withdrawing either new
public path. Remove only the new site-specific rules, External view and
dedicated External transfer/notify entries when no clients depend on them.
Before removing an External view, restore that guest's pre-expansion
Internal-only monitor from its protected backup without resetting alert state.
Keep Internal replicas, existing Lujan/Centro authorities and all ACME update
policies intact. Never restore an entire historical zone/config over later
changes; use a newer SOA serial for targeted DNS reversals.

### BIND version alignment and Webmin review (November 13, 2026)

All four servers now run Debian BIND `1:9.20.30-1~deb13u1`. Centro was
upgraded and tested before upgrading Lujan; TIC/Cordoba already ran this
version. Only the five BIND packages (`bind9`, `bind9-utils`, `bind9-libs`,
`bind9-host`, `bind9-dnsutils`) were upgraded. Configuration backups remain
inside CT25100 and CT26100 at
`/root/dns-bind-9.20.30-prechange-20261113/bind-config.tar.gz`, in protected
root-only directories. Archive comparisons confirmed the BIND configuration
and daemon options were unchanged. Configuration validation and running
daemon version checks passed. Sixteen post-upgrade UDP/TCP assertions on
Lujan/Centro covered Internal answers, public resolution and invalid-DNSSEC
rejection. At the upgrade checkpoint, loaded Intelisis serials remained
Internal `2026111202` and External `2026111300`; later management-name and
ACME updates are described below.

Lujan/Centro have Webmin `2.670`, matching their configured repository's
candidate after refreshing package metadata. Both services are enabled and
active, with the BIND module pointing to `/etc/bind/named.conf` and applying
configuration through `systemctl reload named.service`. Their existing
high-port HTTPS login pages returned HTTP 200 with certificate validation:

| Site | Webmin URL | Internal router destination | Guest backend |
| --- | --- | --- | --- |
| Lujan | `https://ns1.intelisis.com.ar:21002/` | `10.8.0.21:21002` | `192.168.25.100:10000` |
| Centro | `https://ns2.intelisis.com.ar:21002/` | `10.8.0.11:21002` | `192.168.26.100:10000` |
| TIC | `https://ns3.intelisis.com.ar:21002/` | `10.8.0.61:21002` | `192.168.27.100:10000` |
| Cordoba | `https://ns4.intelisis.com.ar:21002/` | `10.8.0.51:21002` | `192.168.24.100:10000` |

After the operator selected Internal-only Webmin access on all sites, the
public NAT rules for `138.121.100.1:21002` (Lujan NAT `*8F`) and
`138.121.102.1:21002` (Centro NAT `*4F`) were disabled. Internal NATs `*91`
and `*51`, respectively, remain enabled. Readback confirmed the rule states;
Internal login pages still returned HTTP 200 with trusted TLS, while TCP
connections to the two withdrawn public endpoints failed from the workstation.
This is not an independent external-vantage test. Public authoritative DNS
port 53 and SSH mappings were not changed. Rollback, only with new approval,
is to re-enable the exact public Webmin NAT rule on the affected router.
Keep HTTPS high-port `21002`; the authoritative ingress policy assigns
HTTPS slot `2` and does not require renumbering this existing assignment.
Their Let's Encrypt certificates
cover the respective NS hostname and expire January 5, 2027.

TIC/Cordoba now also run Webmin `2.670`, installed from the same signed
repository, with Certbot and its RFC2136 plugin `4.0.0`. Webmin is enabled,
uses sessions/TLS, binds to the guest's private address and grants the
dedicated `admin` account only the BIND module, with secondary files under
`/var/cache/bind`. Unique Webmin-only passwords are stored exclusively in
the project-local PVE `secrets.jsonc`, under the respective DNS guest's
`WEBMIN_USER`/`WEBMIN_PASSWORD` fields. Linux root remains locked; PVE-node
passwords were not reused. The protected pre-setup backup on each new guest
is `/root/dns-webmin-setup-prechange-20261113/`.

At this checkpoint, Internal `ns3`/`ns4` A records resolved to the router
addresses above; see the December 21 audit for the later observed `ns3` value.
TIC NAT `*39` / forward filter `*3A` and Cordoba NAT `*6F` / forward filter
`*36` publish only Internal TCP `21002` to guest TCP `10000`. The forward
accepts require destination NAT and precede the existing public-DNS TCP
accepts, retaining earlier blacklist checks. No new public Webmin NAT was
created. Rollback of these new publications is to disable the exact NAT
and corresponding filter rule, not restore an entire router configuration.

Each new guest has its own Let's Encrypt certificate for `ns3` or `ns4`,
expiring February 11, 2027. Separate TSIG keys permit only the matching
External `_acme-challenge.nsN.intelisis.com.ar.` TXT owner; the primary
excludes those identities from Internal-view selection. Guest RFC2136
credentials remain root-only under `/etc/letsencrypt/rfc2136/`. The
primary's protected prechange backup is
`/root/dns-webmin-internal-prechange-20261113/`.
The new `/etc/letsencrypt/renewal-hooks/deploy/50-webmin` hooks pin the NS
certificate identity independently of the guest hostname, validate trust,
expiry and key matching, atomically install root-only PEM/chain files,
restart Webmin and check trusted HTTPS against the bound private address.
Subsequent deployment failures restore the previous certificate.
Certbot renewal timers are enabled on the new guests.

All four certificate renewal dry runs, including deployment hooks, passed.
For Lujan/Centro, use a bounded guest job when verifying renewal: their
120-second DNS propagation wait exceeds the PVE SSH helper's command
timeout. All four normal high-port URLs returned HTTP 200 with trusted
TLS from the workstation. New TIC/Cordoba administrator sessions reached
the BIND module successfully. Existing Lujan/Centro authenticated sessions
and GUI zone writes were not tested; no test wrote zone data through Webmin.
Centro's router held stale negative `ns3`/`ns4` cache entries; flushing its
transient DNS cache restored normal workstation resolution without changing
static records, upstreams or routing.

### Internal-client policy alignment (November 13, 2026)

TIC/Cordoba now match Lujan/Centro's Internal-client policy:

- `localnet`: `10.0.0.0/8`, `192.168.0.0/16`, `172.16.0.0/12`, loopback.
- `publicnet`: `138.121.100.0/22`, `45.238.8.0/22`.
- Both ACLs select the Internal view and authorize Internal queries,
  recursion and cache access. Dedicated Internal-transfer identities and
  External-key exclusions remain in place.
- The new secondaries' External view text is unchanged: authoritative
  queries remain allowed, recursion/cache access denied, with the original
  site-specific transfer keys, zone paths and source addresses.

Each secondary was backed up at
`/root/dns-client-policy-prechange-20261113/bind/`, validated with
`named-checkconf`, reconfigured and tested before proceeding to the next.
Forty workstation-source UDP/TCP assertions across all four servers passed
for Internal management names, Internal `www.aero.com.ar`, public recursion
and invalid-DNSSEC SERVFAIL. Twenty-four signed External-view assertions
confirmed authoritative answers, Internal-only-name NXDOMAIN and recursive
REFUSED responses without RA. Loaded Intelisis serials matched on all four:
Internal `2026111300`, External `2026111318` at the final check; DNS-01
renewals legitimately advance the External serial.

No source NAT or CORE DNS-alias mapping was changed during policy alignment.
The later alias rollout is recorded below; resolver outage/failover behavior
remains untested. Self-monitor timers
remain specific to TIC/Cordoba; this work did not standardize monitoring
or unrelated site-specific listener/daemon settings.

### CORE DNS-alias rollout and TIC recovery (November 13, 2026)

The operator approved applying the alias ring one CORE at a time, without
simulated outages: `.1` targets local DNS; `.9` targets Centro from Lujan,
TIC from Centro, Cordoba from TIC and Lujan from Cordoba.
Pre-change baselines were captured on Lujan, Centro and Cordoba, but TIC
became unreachable before its baseline could be read. **No alias, NAT,
address, routing, tunnel or service changes were applied during this attempt.**

Read-only checks from the development workstation found timeouts on TIC's
canonical API `192.168.20.61:28728`, DNS `192.168.27.100:53`, Internal
Webmin `10.8.0.61:21002` and public authoritative DNS `138.121.101.1:53`.
Known TIC tunnel/public management paths also failed to accept TCP.
Lujan, Centro and Cordoba all lacked a TIC OSPF neighbor and an exact
`192.168.27.0/24` route at inspection. Their enabled TIC WireGuard peers
had stale last-handshake ages of approximately 13-14 minutes, unlike
Centro's other peers. A WireGuard interface's `running` flag did not prove
peer connectivity. Centro's management ARP entry for `192.168.20.61` was
failed; the connected management `/22` alone did not establish reachability.
The inactive TIC L2/management interfaces on Lujan/Centro had older
link-down timestamps and are not, by themselves, proof of the new outage.

These observations establish loss of the inspected TIC paths, not whether
the cause is router state, an uplink, provider reachability or power.
Restore or obtain console-side evidence before resuming; in particular, do
not make TIC Centro's alias backup while it is unreachable.
The baseline still has `.1/32` owned by Lujan and `.9/32` by Centro,
with OSPF-learned routes between sites. Do not duplicate those addresses
or alter OSPF advertisements implicitly as part of NAT changes.

#### Completed ingress alias mappings

After the operator reported restored connectivity, TIC's verified CORE API
and OSPF adjacencies recovered. DNS CT27100 was initially stopped. The
operator authorized starting only that container after storage/quorum
checks; it became running before the guarded start command, so no start
was issued by this attempt. BIND, Webmin, certificate renewal and trusted
Internal HTTPS subsequently validated.

All four cluster COREs now implement the approved mappings for new
ingress UDP/TCP 53 connections:

| CORE | `10.1.1.1` target | `10.1.1.9` target | Rollout status |
| --- | --- | --- | --- |
| Lujan | `192.168.25.100` | `192.168.26.100` | Applied and verified |
| Centro | `192.168.26.100` | `192.168.27.100` | Applied and verified |
| TIC | `192.168.27.100` | `192.168.24.100` | Applied and verified |
| Cordoba | `192.168.24.100` | `192.168.25.100` | Applied and verified |

Ninety-six checks from the four local DNS containers traversed their
respective COREs and passed: both aliases and transports returned the exact
expected `hostname.bind` backend, Internal management and website records,
public recursive A answers and invalid-DNSSEC SERVFAIL. All sixteen alias
NAT counters increased. A separate Centro workstation check confirmed
`.1` reaches `ns2` and `.9` reaches `dns-tic` over both UDP and TCP.
All four trusted Internal high-port Webmin endpoints remained reachable.
Existing source NAT (including hairpin rules), forward filters, alias
addresses, OSPF configuration and direct router DNS-server lists were
verified unchanged during each site's rollout.

| CORE | Retained or retargeted NAT rules | Added NAT rules |
| --- | --- | --- |
| Lujan | `*5/*6` retain local UDP/TCP | `*B2/*B3`: backup UDP/TCP |
| Centro | `*2/*3`: backup UDP/TCP, previously `192.168.26.100` | `*61/*62`: local UDP/TCP |
| TIC | `*2`: local UDP, previously `192.168.25.100`; `*3`: backup UDP, previously `192.168.26.100` | `*3A`: local TCP; `*3B`: backup TCP |
| Cordoba | None | `*70/*71`: local UDP/TCP; `*72/*73`: backup UDP/TCP |

For an explicitly approved rollback, remove only the added NAT IDs and
restore the recorded original `to-addresses` on retargeted IDs. Preserve
all other NAT/filter rules and the existing alias `/32` owners: Lujan `.1`,
Centro `.9`. These are ingress translations; router-generated DNS continues
to use the already configured direct server lists, not an output-NAT scheme.
No new alias addresses or OSPF advertisements were needed.

The first Centro attempt was automatically reverted when public recursion
through TIC timed out. Readback at that checkpoint confirmed
original Centro `.9` rules `*2/*3` again target `192.168.26.100`;
no new Centro alias rules remained. After transit recovery below, Centro
was retried and validated before changing TIC and then Cordoba.
Existing conntrack entries were not flushed; NAT rule changes govern new
connections, while pre-existing translations expire normally.

#### SILICA transit correction

The next blocker was TIC recursive Internet resolution, not Internal
view selection: direct local recursion returned SERVFAIL with EDE
`No Reachable Authority`; direct UDP/TCP queries to `198.41.0.4` also failed.
The guest's default gateway was reachable. TIC had no default route;
its CABASE and Meta BGP sessions were established, with selected public
prefixes present, but the configured, enabled SILICA connection to
`10.32.64.241` (AS7049) had no session at inspection. That provider address
answered router-originated ICMP, so physical/provider adjacency loss alone
was not established.

Read-only SILICA diagnosis found `remote.address=10.32.64.241/30`,
while the intended adjacent peer is host `10.32.64.241` and the local
address is `10.32.64.242/30`. The startup log represents the remote endpoint
as network `10.32.64.240/30`; no SILICA TCP/179 connection or BGP session
was observed. CABASE and Meta had established TCP/179 connections.
The existing SILICA input filter already accepts `0.0.0.0/0`, but no
default route was installed. RouterOS supports subnet-based BGP listeners,
so the prefix was treated as a candidate endpoint mismatch until tested.

With explicit operator approval, only SILICA's `remote.address` was changed
to `10.32.64.241/32`. The session established and BGP installed the active
default through `10.32.64.241`. AS numbers, local endpoint and input/output
filters were unchanged; CABASE/Meta session start times were unchanged.
Direct root-authority UDP/TCP, recursive UDP/TCP, positive DNSSEC validation
(`ietf.org`, AD set) and invalid-DNSSEC rejection all passed from DNS3.
This verified the endpoint correction before resuming the alias rollout.
No static default, alternate DNS forwarder or source-NAT workaround was
introduced. Restoring the previous `/30`, only with new approval, would
reintroduce the observed transit/DNS failure.

Controlled resolver outage and whole-site/network failover tests remain
unperformed; successful alias paths alone do not prove client failover.
Final readback confirmed all four alias maps and public DNS NAT rules,
and the SILICA correction/session/default remained active without resetting
the other peers. All four BIND configurations and DNS/Webmin/renewal
services validated. Twenty-four signed UDP/TCP External-view assertions
still passed for authority, recursion denial and Internal-name isolation.
Loaded Intelisis serials matched across all four servers at this later
checkpoint: Internal `2026111300`, External `2026111320`.

#### Scoped Centro DNS client failover test (November 14, 2026)

With explicit operator approval, one workstation process on
`192.168.26.65` tested the Centro alias order without changing workstation
or router DNS settings. The test used fresh source ports and two temporary
Centro forward-chain drops, each matching only its exact source address and
port, protocol, destination-NAT state, and Centro DNS backend TCP/UDP 53.
The rules were initially disabled, inserted before the existing forward
drop, and protected by a one-shot 55-second RouterOS cleanup schedule before
being enabled. Both rules and the schedule were removed and their absence
verified at the end.

The test client used resolver order `.1` then `.9`, with a one-second
per-server timeout. UDP and TCP each timed out on the targeted Centro
primary request, fell back to `.9`, and returned the exact TIC identity
`dns-tic`. The corresponding drop counters incremented. Independent
workstation UDP/TCP requests outside the scoped source ports continued to
reach Centro (`ns2`) normally. Both aliases and direct DNS backends were
healthy before the test; no public, unrelated client, resolver-list,
NAT-map, routing, BGP, or DNS-server state was changed.

This proves fallback for that controlled resolver process and the tested
Centro-to-TIC path only. It does **not** prove RouterOS CORE-native resolver
failover, general OS/stub-resolver behavior, client fleet behavior, or
whole-site/network outage recovery. Those tests remain unperformed.

### Initial Cordoba Internal DNS pilot (November 12, 2026)

The operator approved one DNS server per cluster and a four-member `.100`
redundancy exception. Cordoba pilot CT `24100`, `dns-cor.intelisis.com.ar`,
is running on `pve-upr-3-cor` at `192.168.24.100`. It is an unprivileged
Debian 13 container with two cores, 1 GiB RAM, 1 GiB swap, 16 GiB on
`ceph_krbd`, VLAN 25 and `onboot=1`. The existing all-guest daily PBS job
includes it; no completed pilot backup or restore has yet been verified.

The pilot serves the Internal forward zones `intelisis.com.ar`, `aero.com.ar`
and `polodesalud.com.ar`, plus `15.168.192.in-addr.arpa`, as secondaries of
Lujan. It also reproduces the existing `intraero.net` and Akamai forwarding
policies, and performs DNSSEC-validating recursive lookups. Its pilot query
and recursion ACL is limited to loopback, `192.168.24.0/24` and
`192.168.15.0/24`. Initially other source networks were refused and no
External service existed. Following public expansion, other sources initially
selected the non-recursive External view. The November 13 Internal-client
alignment above supersedes this historical pilot restriction.

The new dedicated HMAC-SHA256 TSIG identity `dns-cor-internal-transfer`
authorizes only the four Internal zone transfers and selects the Internal
view. Signed NOTIFY from Lujan and successful transfers were verified; an
unsigned AXFR was rejected by the primary and pilot. The dedicated key is
`root:bind`, mode `0640`, on the primary and pilot; key material is not
recorded here. The primary's configuration backup is
`/root/dns-cor-secondary-prechange-20261112/`.

Internal `dns-cor.intelisis.com.ar` is A `192.168.24.100`, TTL 300;
Internal `intelisis.com.ar` serial `2026111202` was verified on Lujan,
Centro and both pilots after the subsequent TIC record addition. Public
resolvers returned NXDOMAIN for the new name.
The primary's protected pre-change zone backup is
`/var/lib/bind/intelisis.com.ar.Internal.hosts.pre-dns-cor-20261112`.
No public zone or delegation was changed.

All four pilot zone serials matched the existing servers. Internal A and PTR
answers, recursive public lookups, valid DNSSEC and rejection of the
intentionally invalid `dnssec-failed.org` were checked. Initial cold queries
occasionally returned SERVFAIL and logs showed unreachable IPv6 destinations;
the IPv4-only pilot was configured with `named -4`, and the tested public
names succeeded after a pilot-only restart. This is limited evidence, not a
general availability guarantee. A temporary pilot-only configuration
pointed its primary at `192.0.2.1`: previously transferred Internal answers
remained authoritative; the original primary was then restored and all four
zone refreshes succeeded. This simulated an unreachable primary and did not
test a real inter-site network partition.

### Initial TIC Internal DNS pilot (November 12, 2026)

CT `27100`, `dns-tic.intelisis.com.ar`, runs on `pve-01-tic` at
`192.168.27.100`, with the same container sizing, operating system, storage,
VLAN and boot policy as the Cordoba pilot. The existing all-guest daily PBS
job includes it; no completed pilot backup or restore has been verified.
Its Internal zone set and special forwarding policies match Cordoba. Query and
recursion access is limited to loopback, `192.168.27.0/24` and
`192.168.16.0/24`; other sources were initially refused. The public expansion
above added an External view and native DNS publication without expanding
Internal access or enabling public recursion.

The primary and TIC use a separate HMAC-SHA256 TSIG identity,
`dns-tic-internal-transfer`, protected as `root:bind` mode `0640`. Signed
NOTIFY and all four zone transfers were verified; unsigned AXFR was rejected.
The primary configuration backup is `/root/dns-tic-secondary-prechange-20261112/`.
Internal `dns-tic.intelisis.com.ar` resolves to `192.168.27.100`, TTL 300;
public resolvers returned NXDOMAIN. The primary's protected pre-change zone
backup is `/var/lib/bind/intelisis.com.ar.Internal.hosts.pre-dns-tic-20261112`.

All four serials matched the primary. Local Internal A and PTR answers,
recursive public lookups and rejection of `dnssec-failed.org` were verified.
As on Cordoba, BIND runs with `-4`; successful tested lookups do not establish
general recursive availability. A pilot-only primary-address substitution to
`192.0.2.1` left previously transferred answers authoritative; the primary
address was restored and refreshes requested for all four zones. This was not
a real network partition test.

**Broader Internal-client readiness remains incomplete:** router upstream lists
and the four-CORE alias ring are now applied as documented above; DHCP/client
resolver settings were not changed by those operations. Before declaring
general readiness, verify backup and restore; validate all legitimate client
subnets, forward-zone behavior and recursive cold-start reliability; test
real pilot-scoped connectivity failure and recovery, local resolver failure and
actual client failover. Public authoritative service is now active as described
above; automatic primary promotion is not included.

#### Self-generated alerts on TIC and Cordoba

The operator clarified that alerts originate on the affected server itself;
there is no cross-host or cross-cluster monitoring. Each pilot runs
[`dns-self-monitor.timer`](systemd/dns-self-monitor.timer) every five minutes.
The [monitor](src/dns_environment/self_monitor.py) checks local BIND status,
each of the four Internal and seven External zones' authoritative serials
against the primary, view-specific local zone expiry, and DNSSEC-validated
external resolution. External SOA queries use the guest's dedicated TSIG
file to select the correct view, including when querying loopback. It queues an alert after three
consecutive failed checks or three consecutive observations of expiry less
than three days away, and a recovery message after a previously alerted check
recovers. Per-check state is retained under `/var/lib/dns-self-monitor`; a
failed enqueue leaves the transition pending for retry and is logged as a
service failure.
These checks do not prove every client, network or DNS lookup works.

Each guest's Postfix submits through `mail.intelisis.com.ar:587`,
requires verified STARTTLS and authenticates with the owner-approved
`infrastructure@intelisis.com.ar` identity. Mail is addressed to
`sistemas@intelisis.com.ar`, with the originating `dns-cor` or `dns-tic` in
the display name and subject.
The credential was securely provisioned from the existing PVE notification
configuration to root-only Postfix maps, without printing it. Messages queue
locally if submission fails; SMTP and the mail service still depend on network
connectivity. The guest uses local BIND first and the existing primary second
for its own resolver, both in running and PVE-persistent configuration.
The prior Postfix configuration is at
`/root/dns-self-alert-mail-prechange-20261112/main.cf` inside the pilot.

The operator approved one labeled delivery test per pilot. On November 12,
each Postfix reported authenticated relay acceptance (`status=sent`, SMTP
`250`) and an empty local queue; recipient inbox receipt was not independently
confirmed. Each initial self-monitor run passed ten checks. After the public
expansion each passed 24 checks with zero failures and no active alerts;
existing Internal alert state was retained.
Unit tests cover alert thresholds, recovery, failed-enqueue retry, serial
validation and expiry warnings. A stopped container or failed host cannot
generate its own alerts; independent monitoring is not part of this design.

For eventual Internal pilot decommission after public rollback, do not restore
the entire historical primary configuration or
zone over later changes. Remove only the relevant `dns-cor` or `dns-tic`
Internal A under a newer serial and verify replication, then remove that
pilot's dedicated key from
the four Internal `allow-transfer` and `also-notify` clauses and from the
Internal view/include, validate and `rndc reconfig`. Preserve the existing
Centro transfer identity and all External settings. After confirming no
clients depend on the pilot, disable/remove the pilot and its key according
to the approved PVE decommission procedure.

| Role | Container | Site | IP Address | Host Node |
| --- | --- | --- | --- | --- |
| Primary (Master) | CT 25100 (`ns1.intelisis.com.ar`) | Lujan | `192.168.25.100` / `138.121.100.1` | `pve-upr-3-luj` |
| Secondary (Replica) | CT 26100 (`ns2.intelisis.com.ar`) | Centro | `192.168.26.100` / `138.121.102.1` | `pve-upr-3-cen` |
| Secondary (Internal + External) | CT 27100 (`dns-tic.intelisis.com.ar`, `ns3`) | TIC | `192.168.27.100` / `138.121.101.1` | `pve-01-tic` |
| Secondary (Internal + External) | CT 24100 (`dns-cor.intelisis.com.ar`, `ns4`) | Cordoba | `192.168.24.100` / `45.238.8.1` | `pve-upr-3-cor` |

### Authoritative Zones

The primary and three secondaries replicate zones across two distinct views:

- **Internal View**: `intelisis.com.ar`, `aero.com.ar`, `polodesalud.com.ar`, and `15.168.192.in-addr.arpa`
- **External View**: The same three forward zones plus reverse zones `100.121.138.in-addr.arpa`, `101.121.138.in-addr.arpa`, `102.121.138.in-addr.arpa`, `103.121.138.in-addr.arpa`.

`pro3d.com.ar` was retired from both BIND views on October 13, 2026. The domain,
its parent delegation, and any future DNS or mail service are now managed by
its owner and are outside this project's scope. No further action on Pro3D is
pending from DNS_ENVIRONMENT.

## Tooling & Inspection

`config/external_dns_reconciliation.yaml` is the canonical DNS-owned
reconciliation ledger. MIKROTIK-MANAGER validates its router-owned
destination-NAT registry independently; it does not maintain a second copy of
this DNS reconciliation data.

A Python CLI tool (`dns-environment`) provides deterministic validation of the reconciliation ledger and live DNS inspection:

```bash
# Validate reconciliation data
.venv/bin/dns-environment validate --reconciliation config/external_dns_reconciliation.yaml

# Check SOA answers at configured DNS server addresses
.venv/bin/dns-environment inspect

# Run test suite
.venv/bin/pytest
```

The inspection command queries SOA records without recursion and only treats
responses carrying the authoritative-answer flag as valid. Use `--reverse` to
include reverse zones, checked against External-view servers only. When run
from an RFC1918 client, BIND may intentionally select its Internal view even
for a public server address; run reverse inspection from an external vantage
to verify public-view behavior. This unsigned command is source/view dependent;
it does not enumerate both split views. Use view-specific `rndc zonestatus`
and External-TSIG queries via the PVE access procedure below when reconciling
both views.

TIC/Cordoba retain their limited Internal ACLs. An unsigned inspection from
another site can select External even at the guest's private address. For
Internal replication evidence, run guest-local view-specific checks through
the approved PVE helper; a cross-site CLI mismatch can reflect view selection
rather than broken replication. Do not broaden ACLs just to make inspection pass.

### Accessing DNS guests for operational verification

Run guest-level checks through the Proxmox VE host that currently runs the
target LXC, using the PVE project's inventory and credential procedure. After
connecting to the trusted PVE host, use read-only commands through `pct exec`,
for example:

```bash
pct exec 25100 -- rndc status
pct exec 25100 -- rndc zonestatus 100.121.138.in-addr.arpa IN External
```

Use CT `25100` on `pve-upr-3-luj` for the primary and CT `26100` on
`pve-upr-3-cen` for the secondary; pilot placements are listed above. Confirm
current placement before access.
Do not connect directly to an LXC from the development workstation, bypass SSH
host-key verification, or expose credentials or TSIG material in command
output. For External-view checks from an RFC1918 source, use the scoped
External TSIG identity without printing its secret; unsigned requests may
select the Internal view according to BIND's client ACLs.

## APPEAR Internal record (November 5, 2026)

The operator initially requested publishing `appear.intelisis.com.ar` in the system BIND
DNS. Its initial Internal-only A record was `192.168.15.105`, TTL 300. Primary CT 25100
on `pve-upr-3-luj` loaded serial `2026110503` at `04:49:13 UTC`; secondary
CT 26100 on `pve-upr-3-cen` loaded the same serial automatically. Both servers
returned authoritative answers, and gateway resolver `192.168.15.1` returned
the same address. No External record or PTR was created.

The first reload failed because the existing static Internal zone file was
`root:root`, mode `0600`, unreadable by BIND. Its on-disk contents were rolled
back with a forward-only serial before retrying. The successful candidate
uses `root:bind`, mode `0640`. Zone and full configuration validation passed;
the External zone and `named.conf.local` hashes were unchanged. Protected
pre-change backups remain on the primary under
`/root/appear-dns-prechange-20261105T044814Z` and
`/root/appear-dns-prechange-20261105T044913Z`. No service restart was performed.
Secondary `zonestatus` and authoritative responses verify replication;
the targeted syslog check returned no transfer lines.

The operator corrected that direct-to-device publication to the existing CORE
high-port NAT scheme, then approved HTTP after native HTTPS remained unverified.
The installed endpoint is **<http://appear.intelisis.com.ar:21051>**:

| View | A record | CORE translation |
| --- | --- | --- |
| Internal | `10.8.0.51` | TCP 21051 to `192.168.15.105:80` |
| External | `45.238.8.15` | TCP 21051 to `192.168.15.105:80` |

Both use TTL 300. At `05:10:40 UTC`, Internal serial `2026110504` and
External serial `2026110302` loaded on both BIND authorities. The dynamic
External zone was frozen only for the edit, validated and thawed; final
primary readback confirmed it unfrozen. The protected pre-change backup is
`/root/appear-core-dns-prechange-20261105T051040Z` on CT 25100.
`named.conf.local` was unchanged. Both Internal authoritative answers and
External answers through Cloudflare and Google matched the intended router
addresses.

CORE-ROUTER-CORDOBA has paired TCP 21051 destination-NAT and connection-mark
rules, a mark-restricted forward accept and an unmarked-dstnat guard. Existing
rules were preserved. The operator-approved legacy HTTP exception has no
source-address restriction; Digest authentication does not encrypt traffic.
SSH, HTTPS and Maintenance Center have no new publication. Authenticated native
configuration GETs succeeded through the hostname and public router address
from the development host; independent Internet-source acceptance was not run.
The assignment is recorded in the
[router endpoint registry](../MIKROTIK_MANAGER/config/public_nat_registry.yaml).

These forward records did not resolve APPEAR's reverse-lookup failure for
DNS gateway `192.168.15.1`. The subsequently approved PTR correction and
remaining resolver-cache blocker are described below. See the
[HEADEND DNS investigation](../../STREAMING/HEADEND/equipment/migration/reports/administrative_endpoints.md).

## Cordoba gateway Internal PTR (November 5, 2026)

The operator approved `192.168.15.1 PTR cordoba.intelisis.com.ar.` without a
new hostname or A-record change. The new Internal-only reverse zone
`15.168.192.in-addr.arpa` has serial `2026110501`, record/default/negative TTL
300, and the existing primary/secondary NS identities. It becomes authoritative
for this Internal /24; no other PTR owners were added.

Primary CT 25100 loaded the zone at `05:23:35 UTC`; secondary CT 26100 loaded
it at `05:23:39 UTC`. Both returned authoritative PTR answers. Existing
`dns-internal-transfer` TSIG, explicit notification and source-address
conventions were reused; secondary logs confirm a successful authenticated
transfer. The first notification preceded secondary configuration and returned
NOTAUTH; the subsequent transfer succeeded. Zone and full configuration checks
passed, and all pre-existing forward/reverse zone files retained their hashes.
Only the Internal reverse-zone declarations and the new zone data were added;
External DNS, existing A records and CORE NAT were unchanged. BIND was
reconfigured, not restarted.

Protected pre-change configurations remain on primary CT 25100 at
`/root/appear-gateway-ptr-prechange-20261105T052335Z` and secondary CT 26100 at
`/root/appear-gateway-ptr-prechange-20261105T052338Z`. Rollback removes only
the new Internal zone declaration and its dedicated file on each server,
validates the configuration and runs `rndc reconfig`; existing forward zones
need no serial change because no A record was changed.

The CORE resolver continued returning its cached NXDOMAIN. RouterOS
`/ip/dns/cache/all` showed the exact probe owner
`1.15.168.192.in-addr.arpa` with approximately 23 hours 49 minutes remaining.
The operator authorized exact-entry invalidation only; the attempted
`/ip/dns/cache/all/remove` returned `no such command`. No whole-cache flush,
static override, resolver change or restart was attempted. At that point APPEAR warning resolution remained blocked on the stale cache.

The operator subsequently authorized one full DNS cache flush on
CORE-ROUTER-CORDOBA. It completed at `05:26:47 UTC`; the gateway immediately
returned the correct PTR with `NOERROR`. The first APPEAR observation still
showed warning 4653071, but it was absent at `05:27:18 UTC` and at all three
subsequent observations through `05:28:48 UTC`. The warning cleared
automatically, with no manual alarm acknowledgement, device change or service
restart. This closes the observed DNS warning within the approved two-minute
verification window; ongoing recurrence monitoring remains appropriate.

## Related

- `../../INFRASTRUCTURE/PVE/` - Proxmox VE host infrastructure and guest provisioning
- `../MIKROTIK-MANAGER/` - Edge router fleet configuration and destination-NAT state
- `../../SERVICES/WEB/` - Ingress reverse-proxy services mapped from DNS endpoints
- `../../SERVICES/MAIL/` - Mailcow mail gateway DNS dependencies
