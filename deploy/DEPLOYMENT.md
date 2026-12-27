# Hostinger VPS deployment — staging first

Target: user's own Ubuntu LTS VPS (recommended at least 4 vCPU, 8 GB RAM and 100 GB storage for evaluation). Verify capacity, architecture and other applications before installing anything. Do not reimage a server, delete existing containers or change existing DNS records without explicit confirmation.

## Required information

- VPS operating system, CPU/RAM/disk and whether it is already running applications.
- Access to the VPS via an authenticated SSH session or hosting administration interface.
- Desired domain/subdomain (e.g. erp.example.com) and DNS ownership.
- A private Git repository for BrickERP and an authorized method for server-side cloning.
- Chosen exact Frappe/ERPNext v15 revisions and tested compatible frappe_docker commit.

## Production pattern

Use the official Frappe Docker project, with a **custom image** that includes ERPNext and BrickERP at build time. See official repository:
https://github.com/frappe/frappe_docker
and its docs for setup, custom images, and production Compose overrides. Do not use the demo pwd.yml as production.

1. Inspect the VPS non-destructively: `cat /etc/os-release`, `nproc`, `free -h`, `df -h`, `ss -tulpn`, `docker ps` (if Docker exists). Review existing websites and backup policy. Choose isolated project name and volumes.
2. Back up existing apps and data. Install current supported Docker Engine and Compose plugin using official instructions if absent. Decide whether the server has an existing reverse proxy; never bind conflicting ports.
3. Put this project into a private Git repository. Copy `apps.example.json` to a protected build directory as apps.json, replacing the repository URL and branch/tag with your own tested revision. Use secure repository authentication and do not bake long-lived secrets into image or commit history.
4. Clone frappe_docker at a selected compatible revision. Follow that revision's documented custom-image build procedure using apps.json and Frappe v15. Select matching Frappe/ERPNext versions. Build once and tag the custom image; all Frappe web/worker/socket/sidecar services use the SAME image tag.
5. Follow the production Compose guide (base compose + database, Redis and HTTPS reverse-proxy overrides) for the selected revision. Set strong database credentials and persist MariaDB and sites volumes; publish only HTTPS/HTTP and required SSH, not database/Redis ports. Run `docker compose config` and review before starting. Keep credentials out of Git and chat. Provision staging with its own volumes, site and subdomain.
6. In that Compose setup, run bench commands from the backend service (replace SITE with the staging hostname):
   - Create a new site using the normal bench new-site workflow; supply strong admin credentials at the prompt, and configure the initial site host/domain.
   - `docker compose exec backend bench --site SITE install-app erpnext`
   - `docker compose exec backend bench --site SITE install-app brick_erp`
   - `docker compose exec backend bench --site SITE migrate`
   - `docker compose exec backend bench --site SITE list-apps`
   - Run the integration tests only on a disposable test site, by the method in README.
   - Configure the site for HTTPS and test login on a phone and laptop.
7. Confirm daily encrypted offsite site/database/files backups and a restore test; monitor disk/RAM, scheduler and worker health. Keep OS and Frappe security patches current. Use test/staging updates before production.
8. After staging acceptance, deploy pinned image/revision to a clean production site; do not disturb any existing sites. Set domain DNS only after confirming exact record/target and preserve existing MX, SPF, DKIM and verification records. Verify certificate, authentication, role access and data persistence.

For a compatible existing Frappe bench, use the README installation route rather than creating another stack.

## Before go-live checklist

- [ ] VPS read-only inspection and deployment target confirmed
- [ ] Frappe, ERPNext and app install/migration tested
- [ ] No demo data, default passwords or guest access
- [ ] Role and link permissions validated with test users
- [ ] Batch, quantity, cancellation and simultaneous dispatch tested
- [ ] Labour balances and settlement policy confirmed
- [ ] ERPNext accounting/stock posting SOP confirmed
- [ ] HTTPS, security updates, backups/restore and support ownership configured
- [ ] Owner approves staging workflow with real sample entries

This is a deployment plan, not a claim that a server has been inspected or changed. Exact commands for initial Docker setup and overrides depend on the selected server and upstream frappe_docker revision.
