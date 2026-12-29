# Desplegar y revertir desde GitHub Actions

Todo esto está preparado y probado en local. **Ningún flujo se ha ejecutado todavía contra AWS**: la confianza del rol, los permisos y la reversión necesitan una ejecución autorizada. [English version](GITHUB-OIDC.md)

## Por qué importa el `sub`

GitHub ahora agrega identificadores permanentes del dueño y del repositorio al campo `sub` de OIDC en los repositorios nuevos. Por ejemplo: `repo:owner@123/platform@456:environment:staging`. Un rol que confía en el texto antiguo (`repo:owner/platform:…`) rechaza esos tokens. Consulta el prefijo real en vez de escribirlo a mano:

```sh
gh api repos/OWNER/REPO/actions/oidc/customization/sub --jq .sub_claim_prefix
```

Si la respuesta está vacía, usa `repo:OWNER/REPO`. Fuentes: [anuncio de GitHub](https://github.blog/changelog/2026-04-23-immutable-subject-claims-for-github-actions-oidc-tokens) · [referencia de OIDC](https://docs.github.com/en/actions/reference/security/oidc).

## 1. Preparar los roles

Crea tu configuración desde [el ejemplo](../config/platform.example.yaml), en modo de despliegue y con una VPC existente. Después genera las entradas. Este comando no llama a AWS:

```sh
python -m devsecops bootstrap-inputs --config platform.yaml \
  --subject-prefix "PREFIJO" \
  --permissions-boundary-arn arn:aws:iam::CUENTA:policy/LIMITE \
  --access-logs-bucket BUCKET_DE_REGISTROS
```

Escribe tres archivos en `.platform/bootstrap/`: las entradas de Terraform y las políticas de plan y de despliegue. Revisa ambas en IAM Access Analyzer. Cubren ECR, ECS, el balanceador y WAF. No permiten borrar recursos ni crear una VPC.

Un administrador de la cuenta revisa y aplica la preparación una sola vez:

```sh
cd terraform/bootstrap
terraform init
terraform plan -var-file=../../.platform/bootstrap/bootstrap.tfvars.json -out=bootstrap.tfplan
terraform apply bootstrap.tfplan
```

Si la cuenta ya tiene el proveedor de GitHub, agrega `--existing-provider-arn` en el comando anterior.

## 2. Configurar GitHub

Crea el entorno indicado en `aws.environment`, con revisores obligatorios y solo la rama de despliegue permitida.

| Nombre | Tipo | Valor |
| --- | --- | --- |
| `AWS_PLAN_ROLE_ARN`, `AWS_DEPLOY_ROLE_ARN`, `AWS_PUBLISH_ROLE_ARN` | Variable | Salida `github_role_arns` |
| `PLATFORM_CONFIGURATION_YAML` | Variable | Contenido de `platform.yaml` |
| `PLATFORM_PLAN_KEY` | Secreto | Texto aleatorio de 32 caracteres o más. Cifra el plan guardado |
| `PLATFORM_DEPLOY_ENABLED` | Variable | `true`, al final. Hasta entonces se omiten todos los trabajos de AWS |

## 3. Primera entrega

1. Ejecuta **Review and apply a saved AWS plan** con ECR activado y ECS desactivado. Un revisor aprueba el entorno antes de aplicar.
2. Ejecuta el flujo de publicación. Construye, analiza, firma y sube la imagen.
3. Pon el digest publicado en `infrastructure.image_digest`, activa ECS y ejecuta otra vez el plan.

## 4. Revertir

Ejecuta **Restore a signed ECS revision**. El valor por defecto, `previous`, elige la revisión activa más reciente anterior a la que está en servicio. También puedes indicar un ARN exacto. Antes de cambiar el servicio, comprueba que la revisión pertenece a esta carga y verifica la firma de la imagen. Luego espera a que ECS quede estable.

El resumen muestra `set_image_digest`. Cópialo en `infrastructure.image_digest` antes del siguiente plan. Si no, Terraform volverá a desplegar la imagen más nueva.

Este flujo solo revierte la imagen. Para otros cambios de Terraform, revierte el commit y revisa un plan nuevo.

## Aceptación pendiente en AWS

- [ ] El rol de plan se asume desde la rama correcta y se rechaza desde otra.
- [ ] El rol de despliegue se asume solo después de la aprobación.
- [ ] Los permisos generados alcanzan para crear y actualizar todo.
- [ ] Se publica una imagen y se verifica su firma.
- [ ] `previous` restaura la última revisión y el servicio queda estable.
