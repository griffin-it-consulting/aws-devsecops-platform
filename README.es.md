<div align="center">

<a href="https://github.com/griffin-it-consulting"><img src="assets/banner.es.png" alt="AWS 02/07 · AWS DevSecOps Platform" width="100%"></a>

# AWS DevSecOps Platform

**¿Puede AWS WAF bloquear un ataque simulado y permitir el tráfico HTTPS normal?**

[![Estado de las pruebas](https://github.com/griffin-it-consulting/aws-devsecops-platform/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/griffin-it-consulting/aws-devsecops-platform/actions/workflows/ci.yml)

[English](README.md) · [Evidencia (7)](#probada-en-aws) · [Arquitectura](#arquitectura) · [Pruébala](#pruébala) · [Alcance](#alcance) · [Contacto](#contacto)

</div>

## Probada en AWS

La aplicación respondió **HTTP 200** a la solicitud normal. AWS WAF bloqueó el ataque simulado con **HTTP 403**.

26 dic 2026 · AWS CloudShell · `us-east-1` · Código base [`9936fc5`](https://github.com/griffin-it-consulting/aws-devsecops-platform/commit/9936fc5e3854c27541473a690b093395ea8248ee)

<p><a href="assets/aws-test/02-cortafuegos-bloquea.png">
  <picture>
    <source media="(max-width: 700px)" srcset="assets/evidence-mobile-es.svg">
    <img src="assets/evidence-es.svg" width="100%" alt="Resumen de la prueba · AWS WAF · 403 solicitud bloqueada. Solicitud normal HTTP 200. Host simulado HTTP 403. Conexión HTTPS TLS 1.3.">
  </picture>
</a></p>

[Captura original · 1305 × 755](https://raw.githubusercontent.com/griffin-it-consulting/aws-devsecops-platform/main/assets/aws-test/02-cortafuegos-bloquea.png) · [Modo cine](https://griffin-it-consulting.github.io/?lang=es#evidence-devsecops-platform) · [Registro de validación](docs/VALIDATION.md#aws-test--2026-12-26)

<details>
<summary><b>Ver las 7 capturas originales</b></summary>

**01 · Respuestas HTTP y versión de TLS**

[![CloudShell muestra las respuestas 200 y 403 y una conexión TLS 1.3.](assets/aws-test/02-cortafuegos-bloquea.png)](https://raw.githubusercontent.com/griffin-it-consulting/aws-devsecops-platform/main/assets/aws-test/02-cortafuegos-bloquea.png)

[PNG · 1305 × 755](assets/aws-test/02-cortafuegos-bloquea.png) · [Modo cine](https://griffin-it-consulting.github.io/?lang=es#evidence-devsecops-platform)

**02 · Configuración de AWS WAF**

[![Configuración de AWS WAF](assets/aws-test/04-cortafuegos-waf.png)](https://raw.githubusercontent.com/griffin-it-consulting/aws-devsecops-platform/main/assets/aws-test/04-cortafuegos-waf.png)

[PNG · 1305 × 755](assets/aws-test/04-cortafuegos-waf.png) · [Modo cine](https://griffin-it-consulting.github.io/?lang=es#evidence-devsecops-platform/2)

**03 · Despliegue y comprobaciones**

[![Despliegue y comprobaciones](assets/aws-test/01-despliegue.png)](https://raw.githubusercontent.com/griffin-it-consulting/aws-devsecops-platform/main/assets/aws-test/01-despliegue.png)

[PNG · 1305 × 755](assets/aws-test/01-despliegue.png) · [Modo cine](https://griffin-it-consulting.github.io/?lang=es#evidence-devsecops-platform/3)

**Otras capturas**

- [Servicio de ECS](assets/aws-test/03-servicio-ecs.png) · 1305 × 755
- [Balanceadores. También aparece la demostración Container](assets/aws-test/05-balanceador.png) · 1305 × 755
- [Imagen en ECR](assets/aws-test/06-imagen-en-ecr.png) · 1305 × 755
- [Retiro de recursos y comprobaciones finales](assets/aws-test/07-eliminado-y-comprobado.png) · 1305 × 755

</details>

- **HTTPS** · TLS 1.3 y una tarea de Fargate saludable detrás del balanceador. [Registro](docs/VALIDATION.md#aws-test--2026-12-26)
- **Limpieza** · 43 recursos creados y 43 eliminados con Terraform. [Captura](assets/aws-test/07-eliminado-y-comprobado.png)
- **Seguridad** · Análisis del código, dependencias, infraestructura e imagen de ejemplo. [Análisis](https://github.com/griffin-it-consulting/aws-devsecops-platform/actions/runs/52077163402)

> **Límite de la prueba.** El despliegue fue manual. Falta probar la entrega y la reversión automáticas. [Alcance](#alcance)

<details>
<summary><b>Resultados y condiciones de la prueba</b></summary>

**AWS WAF permitió la solicitud normal y bloqueó la de prueba.** La aplicación respondió `200` a la solicitud normal. WAF devolvió `403` ante una cabecera `Host` simulada. El despliegue fue manual con un certificado temporal autofirmado. La prueba no ejecutó el flujo de entrega de GitHub Actions.

| Qué se probó | Resultado |
| --- | --- |
| Servicio | Un contenedor Fargate en ejecución y sano detrás del balanceador |
| Cifrado | HTTPS con TLS 1.3. El puerto 80 estaba cerrado |
| Firewall web | WAF bloqueó una petición maliciosa simulada (403) y dejó pasar la normal (200) |
| Imagen | El análisis de ECR terminó sin hallazgos |
| Eliminación | 43 recursos creados y 43 eliminados, además de los auxiliares creados a mano |

Prueba temporal en la cuenta del autor con datos de demostración. El entorno se retiró el mismo día. El registro de validación detalla los ajustes de la copia de prueba y los recursos eliminados.

</details>

### Verificación en GitHub Actions

[Pruebas automatizadas](https://github.com/griffin-it-consulting/aws-devsecops-platform/actions/runs/52077163380) · [Seguridad](https://github.com/griffin-it-consulting/aws-devsecops-platform/actions/runs/52077163402) · [0e4a7ef](https://github.com/griffin-it-consulting/aws-devsecops-platform/commit/0e4a7ef8c0985173deb3a68f1d723702cdd062c6)

<details>
<summary><b>Ejecución de referencia y metodología</b></summary>

**GitHub Actions** · [Validación sin credenciales en Ubuntu y Windows](https://github.com/griffin-it-consulting/aws-devsecops-platform/actions/runs/51960443926) · [c77e249](https://github.com/griffin-it-consulting/aws-devsecops-platform/commit/c77e2497a9d3cdcc15d1af66819a12f16fe2f8ff)

Estas comprobaciones no despliegan recursos. La captura de CloudShell corresponde a una prueba independiente.

</details>

## Arquitectura

![Aplicación de muestra · despliegue manual. HTTPS → ALB + AWS WAF → ECS Fargate. Control de acceso · solicitud de prueba. Cliente de prueba → AWS WAF → HTTP 403.](assets/architecture-es.svg)

**¿Qué validó el despliegue manual?** La prueba comparó dos solicitudes contra el mismo balanceador. El certificado era temporal y autofirmado. La entrega por GitHub Actions sigue pendiente.

**Próxima validación.** Verificar en un entorno de prueba que el despliegue utiliza la imagen aprobada y que se puede restaurar la versión anterior.

[Vista de arquitectura](assets/architecture-es.svg) · [Código](terraform/modules/ecs/main.tf) · [Flujo de entrega](.github/workflows/deploy.yml) · [Ver captura relacionada](assets/aws-test/01-despliegue.png)

La configuración se revisa en tu computador. GitHub Actions ejecuta las pruebas, los análisis y las aprobaciones. La parte de AWS es opcional: guarda el estado de Terraform, los permisos y, si se activan, las imágenes y los contenedores.

[Ocho diagramas](architecture/diagrams/README.md) · [Modelo de amenazas](docs/THREAT-MODEL.md) · [Vista general](architecture/diagrams/high-level.png)

<details>
<summary><b>Detalles técnicos</b></summary>

- **Pruebas y análisis.** Workflows reutilizables para código, dependencias, secretos, infraestructura y contenedores.
- **Integridad.** Herramientas fijadas por versión y hash, inventario SPDX y paquete con SHA-256.
- **Entrega en AWS.** Roles OIDC separados, plan guardado y workflows de firma, publicación y vuelta atrás. No se han ejecutado: consulta el [Alcance](#alcance).
- **Perfiles.** `starter` establece la base del repositorio sin AWS. `professional` agrega informe HTML, Terraform y ECR o ECS opcionales. `enterprise` exige políticas OPA y configuración por entorno.
- **Integración.** Puede usar las salidas de [AWS Secure Cloud Foundation](https://github.com/griffin-it-consulting/aws-secure-cloud-foundation/blob/main/README.es.md).

Para comprobar un paquete, pide su hash por un canal independiente:

```sh
python -m devsecops package --verify RELEASE.zip --expected-sha256 SHA256_HEX
```

El hash comprueba que el archivo no cambió. No comprueba quién lo creó.

[Configuración](docs/CONFIGURATION.md) · [Versiones y hashes](versions.lock) · [AWS Well-Architected](docs/WELL-ARCHITECTED.md)

| Carpeta | Contenido |
| --- | --- |
| [devsecops](devsecops/) | Herramienta de línea de comandos: configuración, instalación y empaquetado |
| [workflows](.github/workflows/) | Pruebas, seguridad y entrega |
| [terraform](terraform/) | Permisos, estado y recursos opcionales de AWS |
| [examples](examples/) | Aplicación de muestra y su contenedor |
| [docs](docs/) | Configuración, operación y límites |

</details>

<details>
<summary><b>Problema, decisiones y entregables</b></summary>

## El problema

Tu equipo ya usa GitHub y quiere publicar cambios más seguido. Antes de automatizarlo, alguien tiene que responder:

- ¿Qué se comprueba automáticamente antes de aceptar un cambio?
- ¿Cómo se detecta una contraseña o una dependencia vulnerable a tiempo?
- ¿Quién aprueba lo que llega a producción?
- ¿Cómo se demuestra que lo publicado es lo que se revisó?

Cuando cada repositorio lo resuelve a su manera, los controles se saltan o nadie los mantiene.

## Qué entrega esta demostración

Es un ejemplo completo, con una aplicación de muestra, de cómo revisar y entregar cambios con GitHub Actions usando las mismas reglas en todos los repositorios.

| Pregunta | Qué puedes revisar |
| --- | --- |
| ¿Qué se comprueba? | [Resultados públicos](https://github.com/griffin-it-consulting/aws-devsecops-platform/actions) de pruebas y análisis de seguridad en cada cambio |
| ¿Cómo se incorpora un repositorio? | Una vista previa que muestra qué archivos cambiaría, sin modificarlos |
| ¿Quién aprueba? | Permisos separados para planificar, desplegar y publicar, con aprobación de un plan concreto |
| ¿Se puede comprobar la entrega? | Un paquete reproducible, con el hash de cada archivo y la lista de componentes |
| ¿Cuánto costará en AWS? | Una [estimación](COST-ESTIMATION.md) con sus supuestos. Los recursos vienen desactivados |

</details>

## Pruébala

Valida la configuración Professional y el paquete de distribución en local. Los resultados de WAF provienen de una prueba aparte en AWS.

<details>
<summary><b>Reproducir la prueba local paso a paso</b></summary>

Todo esto se ejecuta en tu computador. Necesitas Git y Python 3.10–3.14. No hace falta una cuenta de AWS y no se crea nada en AWS.

**Windows (PowerShell)**

```powershell
git clone -c core.longpaths=true https://github.com/griffin-it-consulting/aws-devsecops-platform.git
cd aws-devsecops-platform
.\scripts\install.ps1
.\.venv\Scripts\python.exe -m devsecops configure --profile professional
.\.venv\Scripts\python.exe -m devsecops validate
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_platform.py -k distribution -v
```

Si PowerShell bloquea el instalador, usa `powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1`. Se aplica solo a ese comando.

**Linux (Bash)**

```bash
git clone https://github.com/griffin-it-consulting/aws-devsecops-platform.git
cd aws-devsecops-platform
bash scripts/install.sh
.venv/bin/python -m devsecops configure --profile professional
.venv/bin/python -m devsecops validate
.venv/bin/python -m unittest discover -s tests -p test_platform.py -k distribution -v
```

`validate` comprueba la configuración y ejecuta las pruebas de Python. El último comando construye el paquete dos veces y confirma que ambos son idénticos.

Para ver qué cambiaría en un repositorio tuyo, sin modificarlo, usa `python -m devsecops install --into RUTA --dry-run` con el mismo Python del entorno virtual.

[Inicio rápido completo](QUICKSTART.md) (en inglés) · [Guía operativa](docs/GUIA-OPERATIVA.es.md)

</details>

## Alcance

[Registro completo de validación](docs/VALIDATION.md) · Cobertura, riesgos y comprobaciones pendientes

<details>
<summary><b>Cobertura, validaciones anteriores y limitaciones</b></summary>

**Esto es una demostración con datos ficticios.** La aplicación y las configuraciones son ejemplos. No provienen de un cliente y este repositorio no presenta resultados de clientes.

**Qué se validó.** El 25 de diciembre de 2026, GitHub Actions aprobó:

- [12 pruebas de Python, las pruebas de Terraform con un proveedor AWS simulado y las políticas](https://github.com/griffin-it-consulting/aws-devsecops-platform/actions/runs/51781388035), en Linux y Windows.
- [Los análisis de seguridad](https://github.com/griffin-it-consulting/aws-devsecops-platform/actions/runs/51781388033) del código, las dependencias, los secretos, la infraestructura y la imagen de muestra.
- La instalación en Linux con `install.sh`, y el arranque y la parada del contenedor de muestra.

Las mismas comprobaciones se ejecutan en cada cambio.

**Qué no se ha probado en AWS**

- El acceso de GitHub a AWS (OIDC) ni el bootstrap.
- Los workflows de plan, despliegue, publicación, vuelta atrás y empaquetado de versiones, que no tienen ejecuciones registradas. La prueba se lanzó a mano.
- La firma de imágenes ni su procedencia.
- La vuelta a una versión anterior.
- Un certificado público con dominio propio.

**Otros límites**

- Las versiones de los analizadores están fijadas, pero no las de todas sus dependencias. Los resultados pueden variar con el tiempo.
- Un análisis sin hallazgos no garantiza que no existan vulnerabilidades.

**Costos y seguridad.** Ejecutarla en tu computador no genera cargos de AWS. La herramienta comienza en Development Mode, que bloquea las operaciones en AWS. Activar la parte de AWS sí generaría cargos, y GitHub Actions puede cobrar minutos según tu plan. Lee antes la [guía de despliegue](docs/DEPLOYMENT.md) y las [notas de seguridad](SECURITY.md). Los planes que eliminan o reemplazan recursos se rechazan y requieren un procedimiento aparte.

</details>

## Contacto

Indica qué flujo de publicación usas y qué condiciones deberían activar una reversión.

**[Solicitar una revisión](https://griffin-it-consulting.github.io/?lang=es#contacto)** · [Email](mailto:emanuelgm1998@gmail.com)

[Piloto propuesto](COMMERCIAL-BRIEF.es.md) · [Qué cubre](PRODUCT.md) · [Comparar soluciones](https://github.com/griffin-it-consulting/griffin-it-consulting/blob/main/SOLUTIONS.es.md) · [Versión 1.0.0 (preliminar)](https://github.com/griffin-it-consulting/aws-devsecops-platform/releases/tag/v1.0.0)

**Licencia.** [Solo evaluación](LICENSE). Puedes leer el código y probarlo para evaluarlo. El uso comercial, el uso en producción y la redistribución requieren un acuerdo escrito con el autor. No es una licencia de código abierto.

Alcance, precio y soporte se acuerdan por separado. Este repositorio no incluye un servicio gestionado ni un acuerdo de nivel de servicio (SLA). El proyecto es independiente y no está afiliado a AWS ni avalado por AWS.

## Autor

**Emanuel G.Michea** · [GitHub](https://github.com/griffin-it-consulting) · [LinkedIn](https://www.linkedin.com/in/emanuel-g-michea-b6b202449/) · [Griffin IT Consulting](https://griffin-it-consulting.github.io/?lang=es)

<p>
<a href="https://www.credly.com/badges/c7b45e88-75bf-41cf-9637-da95e00c4543"><img src="assets/aws-developer.png" alt="" height="30" align="middle">&nbsp; AWS Certified Developer – Associate</a><br>
<a href="https://www.credly.com/badges/896d0fff-96f8-4eb8-8428-bc3d9430b7ce"><img src="assets/security-plus.png" alt="" height="30" align="middle">&nbsp; CompTIA Security+ ce</a><br>
<a href="https://www.credly.com/badges/f972389d-ac86-4ac6-8838-763461348dc6"><img src="assets/amd-rocm-associate.png" alt="" height="30" align="middle">&nbsp; AMD ROCm Certified Associate</a>
</p>

<p>
<a href="https://www.credly.com/users/emanuel-gonzalez-michea/badges/credly"><img src="assets/credly.png" alt="Credly by Pearson" height="17" align="middle"></a>
</p>

---

<div align="center">

[01 · Secure Cloud Foundation](https://github.com/griffin-it-consulting/aws-secure-cloud-foundation/blob/main/README.es.md) &nbsp; → &nbsp; **02 / 07** &nbsp; → &nbsp; [03 · Container Platform](https://github.com/griffin-it-consulting/aws-container-platform/blob/main/README.es.md)

</div>
