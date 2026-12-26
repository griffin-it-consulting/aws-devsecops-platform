# AWS DevSecOps Platform — piloto propuesto

[English](COMMERCIAL-BRIEF.md) · [Ver la demostración](README.es.md) · [Comparar las demostraciones AWS](https://github.com/griffin-it-consulting/griffin-it-consulting/blob/main/SOLUTIONS.es.md)

Para equipos que usan GitHub y quieren que cada cambio se compruebe igual antes de publicarse.

## Qué decides con el piloto

**¿Qué debe comprobarse antes de aceptar un cambio, y quién aprueba su publicación?**

1. Elegimos un repositorio.
2. Revisamos sus flujos de GitHub Actions, permisos y secretos.
3. Mostramos qué archivos cambiarían, sin modificarlos.
4. Probamos los cambios en una rama y dejamos escrito quién aprueba cada paso.

## Qué recibes

| Entregable | Está completo cuando |
| --- | --- |
| Informe de problemas | Cada problema tiene evidencia, gravedad y una propuesta |
| Cambios propuestos | Están en una rama y sus comprobaciones se ejecutaron en GitHub |
| Reglas de aprobación | Indican quién revisa, quién publica y cómo se vuelve atrás |

Son entregables propuestos. El alcance final, el precio y los plazos se acuerdan por escrito antes de empezar.

## Qué necesito de ti

- Acceso de lectura al repositorio, o una copia.
- El lenguaje que usas y dónde se publica la aplicación.
- La persona que aprueba los cambios.

No envíes contraseñas, claves de acceso ni datos de clientes. Tú conservas el control de tus cuentas y autorizas cada cambio.

## Qué está probado y qué no

En GitHub Actions pasan 12 pruebas de Python en Linux y Windows, las pruebas de Terraform simuladas y los análisis de seguridad, y el contenedor de muestra arranca y responde. La aplicación de muestra también se desplegó una vez a mano en una cuenta de AWS del autor, se probó y se eliminó. La firma de versiones y la entrega en AWS desde GitHub no se han ejecutado. [Registro de validación](docs/VALIDATION.md)

## Qué queda fuera

El desarrollo de tu aplicación, el servicio continuo y la publicación en tu cuenta de AWS, que se acuerda aparte.

El piloto no garantiza ahorros ni el cumplimiento de una norma, y no incluye soporte continuo ni un acuerdo de nivel de servicio (SLA). Los cargos de AWS y de otros proveedores son del dueño de la cuenta. El uso comercial del código requiere un acuerdo aparte.

## Siguiente paso

[Contacta a Emanuel González Michea](https://www.linkedin.com/in/emanuel-gonzalez-michea/) e indica qué lenguaje usas, qué falla o preocupa hoy y dónde se publica tu aplicación.
