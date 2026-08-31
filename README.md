# auditoria-py-demo

Version en Python del codigo de ejemplo para la Actividad 1 (Auditoria de
codigo de una aplicacion). Mismo contenido que la version en TypeScript,
pero mas simple de subir a Sonar: **no requiere paso de compilacion ni
instalar dependencias** (solo usa la libreria estandar de Python), asi
que el workflow de GitHub Actions no necesita pasos extra de build.

`app.py` contiene **15 vulnerabilidades intencionales**, cada una
etiquetada `VULN-N` con su CWE en el comentario.

## Probar que corre localmente (opcional)

```bash
python3 app.py
# abre http://localhost:8000/saludo?nombre=Camilo
```

No necesitas correrlo para que Sonar lo analice; el analisis estatico
lee el codigo, no lo ejecuta.

## Opcion A: SonarCloud + GitHub Actions (recomendada)

1. Crea un repositorio en GitHub y sube todo el contenido de esta
   carpeta (incluida la carpeta `.github/workflows/`).
2. Entra a [sonarcloud.io](https://sonarcloud.io), inicia sesion con tu
   cuenta de GitHub e importa el repositorio. SonarCloud detecta Python
   automaticamente y te da el `projectKey` / `organization`.
3. Ajusta esos dos valores en `sonar-project.properties` si no coinciden
   con lo que te asigno SonarCloud.
4. En SonarCloud, genera un token (My Account -> Security).
5. En GitHub: Settings -> Secrets and variables -> Actions -> New
   repository secret -> nombre `SONAR_TOKEN`, valor el token generado.
6. Haz `git push` a `main` (o abre un Pull Request). Eso dispara el
   workflow en `.github/workflows/build.yml` automaticamente.
7. Revisa los resultados en la pestana **Actions** de GitHub y en el
   dashboard de tu proyecto en SonarCloud (pestana **Issues**).

## Opcion B: SonarQube local (sin GitHub, con Docker)

```bash
docker run -d --name sonarqube -p 9000:9000 sonarqube:community
```

Entra a `http://localhost:9000` (usuario/clave por defecto `admin`/`admin`),
crea un proyecto y un token, descarga el
[SonarScanner CLI](https://docs.sonarsource.com/sonarqube-server/latest/analyzing-source-code/scanners/sonarscanner/)
y ejecuta, dentro de esta carpeta:

```bash
sonar-scanner -Dsonar.host.url=http://localhost:9000 -Dsonar.login=TU_TOKEN
```

## Que hacer con los hallazgos

Para cada uno de los 15 bloques `VULN-N`:

1. Copia el fragmento de codigo que senale la herramienta.
2. Explica por que es una vulnerabilidad (que puede hacer un atacante).
3. Confirma el codigo **CWE** correspondiente (ya sugerido en el
   comentario, pero valida contra lo que reporte Sonar).
4. Propon una solucion concreta (codigo corregido, no solo teoria).

No copies las explicaciones de este README como tu analisis: la rubrica
evalua tu propio desarrollo de cada hallazgo.
