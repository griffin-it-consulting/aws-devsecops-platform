# Signed container delivery with GitHub Actions

[Español](DETALLES.es.md)

> This page keeps the detail of the version tested on December 26, 2026. Later changes are in the [validation record](VALIDATION.md). Start with the [README](../README.md) for a summary.

## Tested in AWS

The application returned **HTTP 200** for a normal request. AWS WAF blocked the simulated attack with **HTTP 403**.

26 Dec 2026 · AWS CloudShell · `us-east-1` · Base revision [`9936fc5`](https://github.com/griffin-it-consulting/aws-devsecops-platform/commit/9936fc5e3854c27541473a690b093395ea8248ee)

<p><a href="../assets/aws-test-4k/02-cortafuegos-bloquea.png">
  <picture>
    <source media="(max-width: 700px)" srcset="../assets/evidence-mobile-en.svg">
    <img src="../assets/evidence-en.svg" width="100%" alt="Test summary · AWS WAF · 403 request blocked. Normal request HTTP 200. Spoofed Host HTTP 403. HTTPS connection TLS 1.3.">
  </picture>
</a></p>

[Original screenshot · 1305 × 755](https://raw.githubusercontent.com/griffin-it-consulting/aws-devsecops-platform/main/assets/aws-test/02-cortafuegos-bloquea.png) · [Cinema mode](https://griffin-it-consulting.github.io/?lang=en#evidence-devsecops-platform) · [Validation record](VALIDATION.md#aws-test--2026-12-26)

<a id="aws-4k"></a>

### AWS screenshots in 4K

Enlarged to 3840 pixels wide using Lanczos interpolation. The original proportions and full frame are preserved. No generative AI was used. For source verification, use the original PNG.

| Screenshot | Original PNG | 4K enlargement |
| --- | --- | --- |
| Deployment checks | [1305 × 755](../assets/aws-test/01-despliegue.png) | [3840 × 2222](../assets/aws-test-4k/01-despliegue.png) |
| CloudShell shows HTTP 200 and 403 responses and a TLS 1.3 connection. | [1305 × 755](../assets/aws-test/02-cortafuegos-bloquea.png) | [3840 × 2222](../assets/aws-test-4k/02-cortafuegos-bloquea.png) |
| ECS service | [1305 × 755](../assets/aws-test/03-servicio-ecs.png) | [3840 × 2222](../assets/aws-test-4k/03-servicio-ecs.png) |
| AWS WAF configuration | [1305 × 755](../assets/aws-test/04-cortafuegos-waf.png) | [3840 × 2222](../assets/aws-test-4k/04-cortafuegos-waf.png) |
| Load balancers. It also shows the Container demonstration | [1305 × 755](../assets/aws-test/05-balanceador.png) | [3840 × 2222](../assets/aws-test-4k/05-balanceador.png) |
| Image in ECR | [1305 × 755](../assets/aws-test/06-imagen-en-ecr.png) | [3840 × 2222](../assets/aws-test-4k/06-imagen-en-ecr.png) |
| Resource cleanup and final checks | [1305 × 755](../assets/aws-test/07-eliminado-y-comprobado.png) | [3840 × 2222](../assets/aws-test-4k/07-eliminado-y-comprobado.png) |

<details>
<summary><b>View all 7 original screenshots</b></summary>

**01 · HTTP responses and TLS version**

[![CloudShell shows HTTP 200 and 403 responses and a TLS 1.3 connection.](../assets/aws-test/02-cortafuegos-bloquea.png)](../assets/aws-test-4k/02-cortafuegos-bloquea.png)

[PNG · 1305 × 755](../assets/aws-test/02-cortafuegos-bloquea.png) · [Cinema mode](https://griffin-it-consulting.github.io/?lang=en#evidence-devsecops-platform)

**02 · AWS WAF configuration**

[![AWS WAF configuration](../assets/aws-test/04-cortafuegos-waf.png)](../assets/aws-test-4k/04-cortafuegos-waf.png)

[PNG · 1305 × 755](../assets/aws-test/04-cortafuegos-waf.png) · [Cinema mode](https://griffin-it-consulting.github.io/?lang=en#evidence-devsecops-platform/2)

**03 · Deployment checks**

[![Deployment checks](../assets/aws-test/01-despliegue.png)](../assets/aws-test-4k/01-despliegue.png)

[PNG · 1305 × 755](../assets/aws-test/01-despliegue.png) · [Cinema mode](https://griffin-it-consulting.github.io/?lang=en#evidence-devsecops-platform/3)

**More screenshots**

- [ECS service](../assets/aws-test/03-servicio-ecs.png) · 1305 × 755
- [Load balancers. It also shows the Container demonstration](../assets/aws-test/05-balanceador.png) · 1305 × 755
- [Image in ECR](../assets/aws-test/06-imagen-en-ecr.png) · 1305 × 755
- [Resource cleanup and final checks](../assets/aws-test/07-eliminado-y-comprobado.png) · 1305 × 755

</details>

- **HTTPS** · TLS 1.3 and one healthy Fargate task behind the load balancer. [Record](VALIDATION.md#aws-test--2026-12-26)
- **Cleanup** · 43 resources created and 43 removed with Terraform. [Screenshot](../assets/aws-test/07-eliminado-y-comprobado.png)
- **Security** · Source, dependency, infrastructure and sample image scans. [Scan](https://github.com/griffin-it-consulting/aws-devsecops-platform/actions/runs/52077163402)

> **Test boundary.** Deployment was manual. Automated delivery and rollback remain untested. [Scope](#scope)

<details>
<summary><b>Results and test conditions</b></summary>

**AWS WAF allowed the normal request and blocked the simulated one.** The application returned `200` for a normal request. WAF returned `403` for a simulated invalid `Host` header. This manual deployment used a temporary self-signed certificate. It did not exercise the GitHub Actions deployment workflow.

| What was tested | Result |
| --- | --- |
| Service | One Fargate container running and healthy behind the load balancer |
| Encryption | HTTPS with TLS 1.3. Port 80 was closed |
| Web firewall | WAF blocked a simulated malicious request (403) and let the normal one through (200) |
| Image | The ECR scan finished with no findings |
| Removal | 43 resources created and 43 deleted, plus the auxiliary ones created by hand |

The test used demo data in the author’s AWS account. The environment was taken down the same day. The validation record lists test-specific settings and cleanup details.

</details>

### GitHub Actions verification

[Automated checks](https://github.com/griffin-it-consulting/aws-devsecops-platform/actions/runs/52077163380) · [Security](https://github.com/griffin-it-consulting/aws-devsecops-platform/actions/runs/52077163402) · [0e4a7ef](https://github.com/griffin-it-consulting/aws-devsecops-platform/commit/0e4a7ef8c0985173deb3a68f1d723702cdd062c6)

<details>
<summary><b>Reference run and methodology</b></summary>

**GitHub Actions** · [Credential-isolated validation on Ubuntu and Windows](https://github.com/griffin-it-consulting/aws-devsecops-platform/actions/runs/51960443926) · [c77e249](https://github.com/griffin-it-consulting/aws-devsecops-platform/commit/c77e2497a9d3cdcc15d1af66819a12f16fe2f8ff)

These checks deploy no resources. The CloudShell screenshot records a separate test.

</details>

## Architecture

![GitHub checks precede a proposed OIDC release. In the manual test, WAF filtered HTTPS at the load balancer before traffic reached a private task.](../assets/architecture-en.svg)

**What did the manual deployment verify?** The test compared two requests to the same load balancer using a temporary self-signed certificate. Deployment through GitHub Actions remains unverified.

**Next validation.** Verify in staging that the deployment uses the approved image and that the previous version can be restored.

[Architecture view](../assets/architecture-en.svg) · [Source](../terraform/modules/ecs/main.tf) · [Delivery workflow](../.github/workflows/deploy.yml) · [Related screenshot](../assets/aws-test/01-despliegue.png)

Configuration is reviewed on your computer. GitHub Actions runs the tests, scans and approvals. The AWS part is optional: it holds Terraform's state, the permissions and, if enabled, the images and containers.

[Eight diagrams](../architecture/diagrams/README.md) · [Threat model](THREAT-MODEL.md) · [Overview](../architecture/diagrams/high-level.png)

<details>
<summary><b>Technical details</b></summary>

- **Tests and scans.** Reusable workflows for code, dependencies, secrets, infrastructure and containers.
- **Integrity.** Tools pinned by version and hash, an SPDX inventory and a package with SHA-256.
- **AWS delivery.** Separate OIDC roles, a saved plan, and workflows for signing, publishing and rollback. They have not been run: see [Scope](#scope).
- **Profiles.** `starter` sets a repository baseline without AWS. `professional` adds an HTML report, Terraform and optional ECR or ECS. `enterprise` requires OPA policies and per-environment configuration.
- **Integration.** Can use the outputs of [AWS Secure Cloud Foundation](https://github.com/griffin-it-consulting/aws-secure-cloud-foundation).

To check a package, ask for its hash through an independent channel:

```sh
python -m devsecops package --verify RELEASE.zip --expected-sha256 SHA256_HEX
```

The hash checks that the file did not change. It does not check who created it.

[Versions and hashes](../versions.lock) · [AWS Well-Architected](WELL-ARCHITECTED.md)

| Folder | Contents |
| --- | --- |
| [devsecops](../devsecops/) | Command-line tool: configuration, installation and packaging |
| [workflows](../.github/workflows/) | Tests, security and delivery |
| [terraform](../terraform/) | Permissions, state and optional AWS resources |
| [examples](../examples/) | Sample application and its container |
| [docs]() | Configuration, operations and limits |

</details>

<details>
<summary><b>Problem, decisions and deliverables</b></summary>

## The problem

Your team already uses GitHub and wants to release changes more often. Before automating that, someone has to answer:

- What is checked automatically before a change is accepted?
- How do you catch a password or a vulnerable dependency in time?
- Who approves what reaches production?
- How do you show that what was released is what was reviewed?

When every repository solves this its own way, checks get skipped or nobody maintains them.

## What this demonstration delivers

It is a worked example, using a sample application, of how to review and deliver changes with GitHub Actions under the same rules in every repository.

| Question | What you can look at |
| --- | --- |
| What is checked? | [Public results](https://github.com/griffin-it-consulting/aws-devsecops-platform/actions) of tests and security scans on every change |
| How is a repository added? | A preview of which files would change, without modifying them |
| Who approves? | Separate permissions to plan, deploy and publish, with approval of one specific plan |
| Can the delivery be checked? | A reproducible package, with a hash for each file and a component list |
| What will it cost in AWS? | An [estimate](../COST-ESTIMATION.md) with its assumptions. Resources are off by default |

</details>

## Try it

Validate the Professional configuration and the release package locally. The WAF results below the banner come from a separate AWS test.

<details>
<summary><b>Run the local test step by step</b></summary>

Everything here runs on your computer. You need Git and Python 3.10–3.14. No AWS account is needed and nothing is created in AWS.

**Windows (PowerShell)**

```powershell
git clone -c core.longpaths=true https://github.com/griffin-it-consulting/aws-devsecops-platform.git
cd aws-devsecops-platform
.\scripts\install.ps1
.\.venv\Scripts\python.exe -m devsecops configure --profile professional
.\.venv\Scripts\python.exe -m devsecops validate
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_platform.py -k distribution -v
```

If PowerShell blocks the installer, run `powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1`. It applies only to that command.

**Linux (Bash)**

```bash
git clone https://github.com/griffin-it-consulting/aws-devsecops-platform.git
cd aws-devsecops-platform
bash scripts/install.sh
.venv/bin/python -m devsecops configure --profile professional
.venv/bin/python -m devsecops validate
.venv/bin/python -m unittest discover -s tests -p test_platform.py -k distribution -v
```

`validate` checks the configuration and runs the Python tests. The last command builds the package twice and confirms that both copies are identical.

To see what would change in one of your repositories, without modifying it, run `python -m devsecops install --into PATH --dry-run` with the same virtual environment's Python.

[Full quick start](../QUICKSTART.md) · [Configuration](CONFIGURATION.md)

</details>

## Scope

[Full validation record](VALIDATION.md) · Coverage, risks and open checks

<details>
<summary><b>Coverage, previous checks and limitations</b></summary>

**This is a demonstration with fictitious data.** The application and configurations are examples. They do not come from a client, and this repository reports no client results.

**What was checked.** On 25 December 2026, GitHub Actions passed:

- [12 Python tests, the Terraform tests with a simulated AWS provider and the policies](https://github.com/griffin-it-consulting/aws-devsecops-platform/actions/runs/51781388035), on Linux and Windows.
- [The security scans](https://github.com/griffin-it-consulting/aws-devsecops-platform/actions/runs/51781388033) of the code, dependencies, secrets, infrastructure and sample image.
- Installation on Linux with `install.sh`, and the start and stop of the sample container.

The same checks run on every change.

**What has not been tested in AWS**

- GitHub access to AWS (OIDC) and the bootstrap.
- The plan, deployment, publishing, rollback and release packaging workflows, which have no recorded runs. The test was launched by hand.
- Image signing and provenance.
- Returning to a previous version.
- A public certificate with its own domain.

**Other limits**

- Scanner versions are pinned, but not all of their dependencies. Results can change over time.
- A scan with no findings does not guarantee that there are no vulnerabilities.

**Costs and safety.** Running it on your computer creates no AWS charges. The tool starts in Development Mode, which blocks AWS operations. Enabling the AWS part would create charges, and GitHub Actions may charge for minutes depending on your plan. Read the [deployment guide](DEPLOYMENT.md) and the [security notes](../SECURITY.md) first. Plans that delete or replace resources are rejected and need a separate procedure.

</details>
