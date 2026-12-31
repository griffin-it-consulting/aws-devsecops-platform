<img src="assets/banner.png" alt="Griffin IT Consulting™ · AWS SERIES 02 / 07 · DevSecOps Platform · Secure delivery · GitHub Actions · OIDC · WAF · Emanuel G. Michea" width="100%">

# Container delivery with security gates in GitHub Actions

[Español](README.es.md) · [![Checks](https://github.com/griffin-it-consulting/aws-devsecops-platform/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/griffin-it-consulting/aws-devsecops-platform/actions/workflows/ci.yml) [![Security](https://github.com/griffin-it-consulting/aws-devsecops-platform/actions/workflows/security.yml/badge.svg?branch=main)](https://github.com/griffin-it-consulting/aws-devsecops-platform/actions/workflows/security.yml)

- **Problem:** take a code change to AWS without permanent keys and without publishing an image nobody reviewed.
- **What I built:** GitHub workflows that scan, sign, deploy and roll back, and the infrastructure that receives them.
- **Technologies:** GitHub Actions, OIDC, Terraform, ECS Fargate, WAF, ECR, Checkov, Trivy and Cosign.
- **Result:** the scans run on every change. On AWS, the service answered over HTTPS and WAF blocked a simulated malicious request.
- **Limit:** I launched that deployment by hand. **Delivery from GitHub and rollback are ready, but have never run against AWS.**

<a id="architecture"></a>

## From code to service

![GitHub checks precede a proposed OIDC release. In the manual test, WAF filtered HTTPS at the load balancer before traffic reached a private task.](assets/architecture-en.svg)

WAF evaluates requests at the load balancer. The manual test used a temporary certificate. Automated delivery still needs an end-to-end run.

[Open full size](assets/architecture-en.svg) · [Detailed views](architecture/diagrams/README.md) · [Implementation](.github/workflows/deploy.yml) · [AWS Architecture Icons](https://aws.amazon.com/architecture/icons/)

<a id="tested-in-aws"></a>

## Tested in AWS

[![CloudShell shows a normal request with 200, a simulated malicious one with 403 and a TLS 1.3 connection](assets/evidence-1920/02-cortafuegos-bloquea.png)](assets/evidence-full-hd/02-cortafuegos-bloquea.png)

[Full HD · 1920 × 1080](assets/evidence-full-hd/02-cortafuegos-bloquea.png) · [No margins](assets/evidence-1920/02-cortafuegos-bloquea.png) · [Original](assets/aws-test/02-cortafuegos-bloquea.png) · [4K](assets/aws-test-4k/02-cortafuegos-bloquea.png)

<details>
<summary>View all 7 screenshots and resolutions</summary>

The enlargements preserve the original content. The Full HD version adds margins to avoid cropping.

| Screenshot | Full HD | No margins | Original | 4K |
| --- | --- | --- | --- | --- |
| 01 · AWS WAF request filtering | [Full HD](assets/evidence-full-hd/02-cortafuegos-bloquea.png) | [1920 × 1111](assets/evidence-1920/02-cortafuegos-bloquea.png) | [Original](assets/aws-test/02-cortafuegos-bloquea.png) | [4K](assets/aws-test-4k/02-cortafuegos-bloquea.png) |
| 02 · Web access control | [Full HD](assets/evidence-full-hd/04-cortafuegos-waf.png) | [1920 × 1111](assets/evidence-1920/04-cortafuegos-waf.png) | [Original](assets/aws-test/04-cortafuegos-waf.png) | [4K](assets/aws-test-4k/04-cortafuegos-waf.png) |
| 03 · Deployment checks | [Full HD](assets/evidence-full-hd/01-despliegue.png) | [1920 × 1111](assets/evidence-1920/01-despliegue.png) | [Original](assets/aws-test/01-despliegue.png) | [4K](assets/aws-test-4k/01-despliegue.png) |
| 04 · Container service | [Full HD](assets/evidence-full-hd/03-servicio-ecs.png) | [1920 × 1111](assets/evidence-1920/03-servicio-ecs.png) | [Original](assets/aws-test/03-servicio-ecs.png) | [4K](assets/aws-test-4k/03-servicio-ecs.png) |
| 05 · HTTPS load balancer | [Full HD](assets/evidence-full-hd/05-balanceador.png) | [1920 × 1111](assets/evidence-1920/05-balanceador.png) | [Original](assets/aws-test/05-balanceador.png) | [4K](assets/aws-test-4k/05-balanceador.png) |
| 06 · Published image | [Full HD](assets/evidence-full-hd/06-imagen-en-ecr.png) | [1920 × 1111](assets/evidence-1920/06-imagen-en-ecr.png) | [Original](assets/aws-test/06-imagen-en-ecr.png) | [4K](assets/aws-test-4k/06-imagen-en-ecr.png) |
| 07 · Infrastructure cleanup | [Full HD](assets/evidence-full-hd/07-eliminado-y-comprobado.png) | [1920 × 1111](assets/evidence-1920/07-eliminado-y-comprobado.png) | [Original](assets/aws-test/07-eliminado-y-comprobado.png) | [4K](assets/aws-test-4k/07-eliminado-y-comprobado.png) |

[Test archive](docs/DETAILS.md#aws-4k)

</details>

One container, 43 resources created and 43 deleted. The certificate was temporary and self-signed. [Record](docs/VALIDATION.md#aws-test--2026-12-26) · [Other screenshots](docs/DETAILS.md#tested-in-aws)

## Try it

On Linux, without an AWS account:

```bash
git clone https://github.com/griffin-it-consulting/aws-devsecops-platform.git
cd aws-devsecops-platform
bash scripts/install.sh
.venv/bin/python -m devsecops configure --profile professional
.venv/bin/python -m devsecops validate
```

[On Windows](docs/DETAILS.md#try-it)

## Three decisions and their reasons

**A separate role to plan, publish and deploy.** If someone compromises the workflow that only reads, they do not gain permission to change the service.

**Trust the repository's identifier, not only its name.** GitHub now adds permanent numbers to the identity of newer repositories. The earlier policy used only the name, and AWS would have rejected the connection. I found it while preparing the deployment. It is fixed, with tests.

**Rollback checks the signature before acting.** Returning to an earlier version is also a deployment. The workflow picks the latest earlier active version, checks its signature and waits until ECS is stable.

## What is missing

1. Create the roles in AWS with the [OIDC guide](docs/GITHUB-OIDC.md).
2. Run a complete delivery from GitHub and keep the evidence.
3. Publish a faulty version on purpose and time the rollback.
4. Use a domain and a public certificate.

[Technical detail](docs/DETAILS.md) · [Operations](docs/OPERATIONS.md) · [Threat model](docs/THREAT-MODEL.md) · [Security](SECURITY.md)

The code can be read and evaluated. [Other uses need an agreement](LICENSE).

---

<a name="credentials"></a>
<p>
  <strong>Emanuel G. Michea</strong> &nbsp;·&nbsp; <sub>Cloud Engineer</sub><br>
  <sub>
    <a href="https://www.credly.com/badges/c7b45e88-75bf-41cf-9637-da95e00c4543"><img src="assets/credentials/aws-developer-associate.png" height="30" width="30" align="middle" alt="">&nbsp;AWS Certified Developer – Associate</a><br>
    <a href="https://www.credly.com/badges/896d0fff-96f8-4eb8-8428-bc3d9430b7ce"><img src="assets/credentials/comptia-security-plus.png" height="30" width="30" align="middle" alt="">&nbsp;CompTIA Security+ ce</a><br>
    <a href="https://www.credly.com/badges/f972389d-ac86-4ac6-8838-763461348dc6"><img src="assets/credentials/amd-rocm-associate.png" height="30" width="30" align="middle" alt="">&nbsp;AMD ROCm Certified Associate</a>
  </sub>
</p>
<p>
  <sub><a href="https://www.linkedin.com/in/emanuel-g-michea-b6b202449/"><img src="assets/credentials/linkedin.svg" height="22" width="22" align="middle" alt="">&nbsp;LinkedIn</a>&nbsp;&nbsp;&nbsp;<a href="mailto:emanuelgm1998@gmail.com"><img src="assets/credentials/email.svg" height="19" width="19" align="middle" alt="">&nbsp;Email</a></sub>
</p>
