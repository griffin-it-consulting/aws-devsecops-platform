<img src="assets/banner.es.png" alt="Griffin IT Consulting™ · SERIE AWS 02 / 07 · DevSecOps Platform · Entrega segura · GitHub Actions · OIDC · WAF · Emanuel G. Michea" width="100%">

# Entrega de contenedores con controles de seguridad en GitHub Actions

[English](README.md) · [![Pruebas](https://github.com/griffin-it-consulting/aws-devsecops-platform/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/griffin-it-consulting/aws-devsecops-platform/actions/workflows/ci.yml) [![Seguridad](https://github.com/griffin-it-consulting/aws-devsecops-platform/actions/workflows/security.yml/badge.svg?branch=main)](https://github.com/griffin-it-consulting/aws-devsecops-platform/actions/workflows/security.yml)

- **Problema:** llevar un cambio de código hasta AWS sin claves permanentes y sin publicar una imagen que nadie revisó.
- **Qué construí:** flujos de GitHub que analizan, firman, despliegan y revierten, y la infraestructura que los recibe.
- **Tecnologías:** GitHub Actions, OIDC, Terraform, ECS Fargate, WAF, ECR, Checkov, Trivy y Cosign.
- **Resultado:** los análisis se ejecutan en cada cambio. En AWS, el servicio respondió por HTTPS y WAF bloqueó una petición maliciosa simulada.
- **Límite:** ese despliegue lo lancé a mano. **La entrega desde GitHub y la reversión están listas, pero nunca se han ejecutado contra AWS.**

<a id="arquitectura"></a>

## Del código al servicio

![La entrega con OIDC sigue a las pruebas de GitHub. En la prueba manual, WAF filtró HTTPS en el balanceador antes de la tarea privada.](assets/architecture-es.svg)

WAF evalúa las solicitudes en el balanceador. La prueba manual usó un certificado temporal. Falta probar la entrega automática de extremo a extremo.

[Ampliar diagrama](assets/architecture-es.svg) · [Detalle técnico](architecture/diagrams/README.md) · [Implementación](.github/workflows/deploy.yml) · [AWS Architecture Icons](https://aws.amazon.com/architecture/icons/)

<a id="probada-en-aws"></a>

## Probada en AWS

[![CloudShell muestra una petición normal con 200, una maliciosa simulada con 403 y conexión TLS 1.3](assets/evidence-1920/02-cortafuegos-bloquea.png)](assets/evidence-full-hd/02-cortafuegos-bloquea.png)

[Full HD · 1920 × 1080](assets/evidence-full-hd/02-cortafuegos-bloquea.png) · [Sin márgenes](assets/evidence-1920/02-cortafuegos-bloquea.png) · [Original](assets/aws-test/02-cortafuegos-bloquea.png) · [4K](assets/aws-test-4k/02-cortafuegos-bloquea.png)

<details>
<summary>Ver las 7 capturas y sus resoluciones</summary>

Las ampliaciones conservan el contenido original. La versión Full HD añade márgenes para evitar recortes.

| Captura | Full HD | Sin márgenes | Original | 4K |
| --- | --- | --- | --- | --- |
| 01 · Filtrado de solicitudes con AWS WAF | [Full HD](assets/evidence-full-hd/02-cortafuegos-bloquea.png) | [1920 × 1111](assets/evidence-1920/02-cortafuegos-bloquea.png) | [Original](assets/aws-test/02-cortafuegos-bloquea.png) | [4K](assets/aws-test-4k/02-cortafuegos-bloquea.png) |
| 02 · Control de acceso web | [Full HD](assets/evidence-full-hd/04-cortafuegos-waf.png) | [1920 × 1111](assets/evidence-1920/04-cortafuegos-waf.png) | [Original](assets/aws-test/04-cortafuegos-waf.png) | [4K](assets/aws-test-4k/04-cortafuegos-waf.png) |
| 03 · Comprobaciones del despliegue | [Full HD](assets/evidence-full-hd/01-despliegue.png) | [1920 × 1111](assets/evidence-1920/01-despliegue.png) | [Original](assets/aws-test/01-despliegue.png) | [4K](assets/aws-test-4k/01-despliegue.png) |
| 04 · Servicio de contenedores | [Full HD](assets/evidence-full-hd/03-servicio-ecs.png) | [1920 × 1111](assets/evidence-1920/03-servicio-ecs.png) | [Original](assets/aws-test/03-servicio-ecs.png) | [4K](assets/aws-test-4k/03-servicio-ecs.png) |
| 05 · Balanceador HTTPS | [Full HD](assets/evidence-full-hd/05-balanceador.png) | [1920 × 1111](assets/evidence-1920/05-balanceador.png) | [Original](assets/aws-test/05-balanceador.png) | [4K](assets/aws-test-4k/05-balanceador.png) |
| 06 · Imagen publicada | [Full HD](assets/evidence-full-hd/06-imagen-en-ecr.png) | [1920 × 1111](assets/evidence-1920/06-imagen-en-ecr.png) | [Original](assets/aws-test/06-imagen-en-ecr.png) | [4K](assets/aws-test-4k/06-imagen-en-ecr.png) |
| 07 · Retiro de infraestructura | [Full HD](assets/evidence-full-hd/07-eliminado-y-comprobado.png) | [1920 × 1111](assets/evidence-1920/07-eliminado-y-comprobado.png) | [Original](assets/aws-test/07-eliminado-y-comprobado.png) | [4K](assets/aws-test-4k/07-eliminado-y-comprobado.png) |

[Archivo de pruebas](docs/DETALLES.es.md#aws-4k)

</details>

Un contenedor, 43 recursos creados y 43 borrados. El certificado era temporal y autofirmado. [Registro](docs/VALIDATION.md#aws-test--2026-12-26) · [Otras capturas](docs/DETALLES.es.md#probada-en-aws)

## Cómo probarlo

En Linux, sin cuenta de AWS:

```bash
git clone https://github.com/griffin-it-consulting/aws-devsecops-platform.git
cd aws-devsecops-platform
bash scripts/install.sh
.venv/bin/python -m devsecops configure --profile professional
.venv/bin/python -m devsecops validate
```

[En Windows](docs/DETALLES.es.md#pruébala)

## Tres decisiones y su motivo

**Un rol distinto para planificar, publicar y desplegar.** Si alguien compromete el flujo que solo lee, no obtiene permiso para cambiar el servicio.

**Confiar en el identificador del repositorio, no solo en su nombre.** GitHub ahora agrega números permanentes a la identidad de los repositorios nuevos. La política anterior usaba solo el nombre, y AWS habría rechazado la conexión. Lo encontré al preparar el despliegue y está corregido, con pruebas.

**La reversión comprueba la firma antes de actuar.** Volver a una versión anterior también es un despliegue. El flujo elige la última versión activa previa, revisa su firma y espera a que ECS quede estable.

## Qué falta

1. Crear los roles en AWS con la [guía de OIDC](docs/GITHUB-OIDC.es.md).
2. Ejecutar una entrega completa desde GitHub y guardar la evidencia.
3. Publicar una versión defectuosa a propósito y medir la reversión.
4. Usar un dominio y un certificado público.

[Detalle técnico](docs/DETALLES.es.md) · [Operación](docs/GUIA-OPERATIVA.es.md) · [Modelo de amenazas](docs/THREAT-MODEL.md) · [Seguridad](SECURITY.md)

El código se puede leer y evaluar. [Otros usos requieren acuerdo](LICENSE).

---

<a name="credenciales"></a>
<p>
  <strong>Emanuel G. Michea</strong> &nbsp;·&nbsp; <sub>Cloud Engineer</sub><br>
  <sub>
    <a href="https://www.credly.com/badges/c7b45e88-75bf-41cf-9637-da95e00c4543"><img src="assets/credentials/aws-developer-associate.png" height="30" width="30" align="middle" alt="">&nbsp;AWS Certified Developer – Associate</a><br>
    <a href="https://www.credly.com/badges/896d0fff-96f8-4eb8-8428-bc3d9430b7ce"><img src="assets/credentials/comptia-security-plus.png" height="30" width="30" align="middle" alt="">&nbsp;CompTIA Security+ ce</a><br>
    <a href="https://www.credly.com/badges/f972389d-ac86-4ac6-8838-763461348dc6"><img src="assets/credentials/amd-rocm-associate.png" height="30" width="30" align="middle" alt="">&nbsp;AMD ROCm Certified Associate</a>
  </sub>
</p>
<p>
  <sub><a href="https://www.linkedin.com/in/emanuel-g-michea-b6b202449/"><img src="assets/credentials/linkedin.svg" height="22" width="22" align="middle" alt="">&nbsp;LinkedIn</a>&nbsp;&nbsp;&nbsp;<a href="mailto:emanuelgm1998@gmail.com"><img src="assets/credentials/email.svg" height="19" width="19" align="middle" alt="">&nbsp;Correo</a></sub>
</p>
