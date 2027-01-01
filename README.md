<img src="assets/banner.png" alt="Griffin IT Consulting™ · AWS SERIES 02 / 07 · DevSecOps Platform · Secure delivery · GitHub Actions · OIDC · WAF · Emanuel G. Michea" width="100%">

# Container delivery with security gates in GitHub Actions

**English** · [Español](README.es.md) · [AWS portfolio](https://griffin-it-consulting.github.io/?lang=en#projects) · [![Checks](https://github.com/griffin-it-consulting/aws-devsecops-platform/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/griffin-it-consulting/aws-devsecops-platform/actions/workflows/ci.yml) [![Security](https://github.com/griffin-it-consulting/aws-devsecops-platform/actions/workflows/security.yml/badge.svg?branch=main)](https://github.com/griffin-it-consulting/aws-devsecops-platform/actions/workflows/security.yml)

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

[![CloudShell shows a normal request with 200, a simulated malicious one with 403 and a TLS 1.3 connection](assets/aws-test-4k/02-cortafuegos-bloquea.png)](assets/aws-test-4k/02-cortafuegos-bloquea.png)

<details>
<summary>View all 7 screenshots · 4K</summary>

1. [AWS WAF request filtering](assets/aws-test-4k/02-cortafuegos-bloquea.png)
2. [Web access control](assets/aws-test-4k/04-cortafuegos-waf.png)
3. [Deployment checks](assets/aws-test-4k/01-despliegue.png)
4. [Container service](assets/aws-test-4k/03-servicio-ecs.png)
5. [HTTPS load balancer](assets/aws-test-4k/05-balanceador.png)
6. [Published image](assets/aws-test-4k/06-imagen-en-ecr.png)
7. [Infrastructure cleanup](assets/aws-test-4k/07-eliminado-y-comprobado.png)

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
<div align="center">
<p><strong>Emanuel G. Michea</strong><br>Cloud Engineer</p>
<table>
  <tr>
    <td align="center" valign="top" width="180">
      <a href="https://www.credly.com/badges/c7b45e88-75bf-41cf-9637-da95e00c4543"><img src="assets/credentials/aws-developer-associate.png" width="44" height="44" alt=""><br><sub>AWS Certified<br>Developer Associate</sub></a>
    </td>
    <td align="center" valign="top" width="180">
      <a href="https://www.credly.com/badges/896d0fff-96f8-4eb8-8428-bc3d9430b7ce"><img src="assets/credentials/comptia-security-plus.png" width="44" height="44" alt=""><br><sub>CompTIA<br>Security+ ce</sub></a>
    </td>
    <td align="center" valign="top" width="180">
      <a href="https://www.credly.com/badges/f972389d-ac86-4ac6-8838-763461348dc6"><img src="assets/credentials/amd-rocm-associate.png" width="44" height="44" alt=""><br><sub>AMD ROCm<br>Certified Associate</sub></a>
    </td>
  </tr>
</table>
<p>
  <a href="https://www.linkedin.com/in/emanuel-g-michea-b6b202449/"><img src="assets/credentials/linkedin.svg" width="18" align="absmiddle" alt="">&nbsp;LinkedIn</a>
  &emsp;·&emsp;
  <a href="mailto:emanuelgm1998@gmail.com"><img src="assets/credentials/email.svg" width="18" align="absmiddle" alt="">&nbsp;Email</a>
</p>
</div>
