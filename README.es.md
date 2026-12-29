<img src="assets/banner.es.png" alt="Entrega de contenedores con controles. Emanuel G. Michea, Cloud Engineer" width="100%">

# Entrega de contenedores con controles de seguridad en GitHub Actions

[English](README.md) · [![Pruebas](https://github.com/griffin-it-consulting/aws-devsecops-platform/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/griffin-it-consulting/aws-devsecops-platform/actions/workflows/ci.yml) [![Seguridad](https://github.com/griffin-it-consulting/aws-devsecops-platform/actions/workflows/security.yml/badge.svg?branch=main)](https://github.com/griffin-it-consulting/aws-devsecops-platform/actions/workflows/security.yml)

- **Problema:** llevar un cambio de código hasta AWS sin claves permanentes y sin publicar una imagen que nadie revisó.
- **Qué construí:** flujos de GitHub que analizan, firman, despliegan y revierten, y la infraestructura que los recibe.
- **Tecnologías:** GitHub Actions, OIDC, Terraform, ECS Fargate, WAF, ECR, Checkov, Trivy y Cosign.
- **Resultado:** los análisis se ejecutan en cada cambio. En AWS, el servicio respondió por HTTPS y WAF bloqueó una petición maliciosa simulada.
- **Límite:** ese despliegue lo lancé a mano. **La entrega desde GitHub y la reversión están listas, pero nunca se han ejecutado contra AWS.**

<a id="arquitectura"></a>

## Del código al servicio

```mermaid
flowchart TB
    C["Cambio"] --> T["Pruebas"] --> S["Análisis de<br/>código,<br/>secretos,<br/>Terraform e<br/>imagen"]
    S -.-> O["OIDC, sin<br/>claves<br/>guardadas"]
    O -.-> F["Firma y<br/>publicación"] -.-> P["Plan aprobado"] -.-> E
    subgraph AWS[Desplegado a mano el 26 dic 2026]
        W["WAF"] --> B["Balanceador<br/>HTTPS"] --> E["ECS Fargate"]
    end
    E -.->|si falla| R["Volver a la<br/>versión<br/>anterior"]
    classDef listo stroke-dasharray: 5 5
    class O,F,P,R listo
```

Continuo: ya funciona o se probó. Punteado: escrito y probado sin AWS.

<a id="probada-en-aws"></a>

## Probada en AWS

[![CloudShell muestra una petición normal con 200, una maliciosa simulada con 403 y conexión TLS 1.3](assets/aws-test/02-cortafuegos-bloquea.png)](assets/aws-test/02-cortafuegos-bloquea.png)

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

---

**Emanuel G. Michea** · Cloud Engineer · [LinkedIn](https://www.linkedin.com/in/emanuel-g-michea-b6b202449/) · [Correo](mailto:emanuelgm1998@gmail.com)

El código se puede leer y evaluar. [Otros usos requieren acuerdo](LICENSE).
