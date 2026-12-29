# Repo Security Audit (skill para agentes)

[Read in English](README.md)

Procedimiento reutilizable y **de solo lectura** para auditar la seguridad de cualquier repositorio —público o privado—, especialmente antes de aceptar contribuciones no confiables o pasar un repo de privado a público. Distingue lo que dicen los archivos de la **configuración efectiva** de GitHub y deja por escrito lo que no se pudo verificar. No certifica que un repositorio sea seguro.

## Contenido

- [`SKILL.md`](SKILL.md): instrucciones principales para el agente, en inglés.
- [`references/`](references/): modelo de confianza, revisión de GitHub, checklist previo a publicar y herramientas opcionales, en inglés.
- [`templates/audit-report.md`](templates/audit-report.md): modelo de informe sin datos sensibles, en inglés.
- [`scripts/workflow_audit.py`](scripts/workflow_audit.py): chequeo local y acotado de YAML (Python + PyYAML). No modifica archivos ni consulta GitHub.
- [`examples/`](examples/): workflows sintéticos, sin credenciales reales ni configuración de proyectos propios. Son fixtures inertes (`if: ${{ false }}`), **no** templates: no los copies a un repo real ni habilites sus jobs.
- [`tests/`](tests/): pruebas del script.

## Uso

Cargá `SKILL.md` como skill de tu agente o seguí sus pasos manualmente. Confirmá alcance y autorización antes de leer un repo privado. Para correr el chequeo local opcional:

```sh
python3 -m pip install -r requirements.txt  # en un entorno virtual, tras revisar la dependencia
python3 scripts/workflow_audit.py /ruta/al/repo/autorizado --json
python3 -m unittest discover -s tests -v
```

El script detecta solo **algunos patrones** en workflows. Cero hallazgos no significa que la CI, las releases o la publicación sean seguras. No pegues resultados de scanners que puedan contener secretos en un issue público o un chat. La revisión manual y los settings efectivos son lo central.

## Estado de publicación

Este es un borrador local. La licencia pública propuesta es MIT (ver `LICENSE`); el nombre del repo, la licencia, el contenido y la publicación requieren aprobación del dueño. Acá no van configuraciones internas, historial privado ni credenciales.

## Fuentes

El modelo de riesgo se apoya en el [análisis técnico del incidente de 1Password de noviembre de 2026](https://1password.com/blog/security-incident-technical-analysis-nov-2026), la [guía de seguridad de GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use), la [guía de visibilidad de repositorios](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/setting-repository-visibility) y [OpenSSF OSPS Baseline](https://baseline.openssf.org/faq.html). Cada referencia técnica tiene sus fuentes. No se reprodujeron notas internas ni textos de terceros.
