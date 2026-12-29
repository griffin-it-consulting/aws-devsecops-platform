<img src="assets/banner.png" alt="Container delivery with security gates. Emanuel G. Michea, Cloud Engineer" width="100%">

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

[![CloudShell shows a normal request with 200, a simulated malicious one with 403 and a TLS 1.3 connection](assets/aws-test/02-cortafuegos-bloquea.png)](assets/aws-test-4k/02-cortafuegos-bloquea.png)

[4K enlargement](assets/aws-test-4k/02-cortafuegos-bloquea.png) · [All screenshots (7)](docs/DETAILS.md#aws-4k)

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

---

**Emanuel G. Michea** · Cloud Engineer · [LinkedIn](https://www.linkedin.com/in/emanuel-g-michea-b6b202449/) · [Email](mailto:emanuelgm1998@gmail.com)

The code can be read and evaluated. [Other uses need an agreement](LICENSE).
