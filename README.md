# KryptoDevStudio | Manual de despliegue web

Guía práctica para conectar Visual Studio Code, GitHub y HostGator mediante Git, GitHub Actions, SSH y rsync. Basada en el proceso realizado con Invitación Jalisco y la arquitectura PHP de TemplateWeb.

**Versión 1.0 · Diciembre de 2026 · Windows + PHP + Vite + cPanel**

> Este manual está diseñado para un repositorio de documentación independiente y publicable. Todos los dominios, usuarios y rutas operativas son ejemplos: sustitúyelos en tu repositorio privado. No publiques credenciales, huellas sin verificar, archivos `.env` reales ni datos de invitados.

## 01 · Mapa de la arquitectura

![Flujo de desarrollo y despliegue: VS Code, GitHub, GitHub Actions y HostGator](assets/flujo.svg)

| Componente | Responsabilidad |
|---|---|
| VS Code / Windows | Editar PHP, Sass y JavaScript; probar localmente |
| Git / GitHub | Versionar el código en un repositorio privado |
| GitHub Actions | Instalar dependencias, compilar y validar |
| SSH + rsync | Autenticar y transferir archivos al hosting |
| HostGator / cPanel | Servir la aplicación PHP y administrar MySQL |
| GitHub Pages | Publicar este manual estático, no ejecutar la aplicación PHP |

**Caso piloto:** se habilitó Jailed Shell en Plan Negocios, se comprobó PHP CLI 8.3, Git y rsync, se autorizó una clave ED25519 y se ejecutó un despliegue manual exitoso. Composer, Node y npm no estaban en el PATH remoto. Por eso se ejecutan en GitHub Actions. La versión PHP web debe verificarse por subdominio; el acceso de Actions debe probarse para cada alojamiento. No se da por completada una auditoría de seguridad ni la automatización por push.

## 02 · Preparar el proyecto local

**Requisitos:** Git, PHP 8.2+ (para el piloto), Composer 2, Node.js 22, npm, VS Code y MySQL para pruebas completas. Abre PowerShell en la raíz del proyecto.

```powershell
php -v
composer --version
git --version
node --version
npm --version
```

Si estás instalando por primera vez:

```powershell
composer install
npm install
Copy-Item .env.example .env
npm run build
```

Configura el `.env` local y crea la base local. Si los lockfiles ya existen, usa `npm ci` en lugar de `npm install`. Conserva `composer.lock` y `package-lock.json` en Git. No sobrescribas un `.env` existente.

Para trabajar con recursos compilados, establece `VITE_DEV=false` y `APP_URL=http://localhost:8000`. Abre dos terminales:

```powershell
# Terminal 1: servidor PHP
php -S localhost:8000 -t public
```

```powershell
# Terminal 2: compilación continua (script del template)
npm run watch
```

Abre http://localhost:8000. Esta configuración sirve CSS y JS desde PHP. No expongas el servidor de desarrollo a Internet. El modo `npm run dev` necesita que el navegador pueda acceder a Vite y que su origen esté permitido; para el piloto usamos watch.

## 03 · Crear el repositorio privado

En GitHub crea un repositorio **Private**, vacío, para la aplicación PHP. No lo confundas con el repositorio de este manual.

Copia las reglas de [gitignore.example](templates/gitignore.example) y [gitattributes.example](templates/gitattributes.example) a `.gitignore` y `.gitattributes` respectivamente. El segundo normaliza el código a LF, útil entre Windows y Linux.

```powershell
# Solo si todavía no existe un repositorio local
git init -b main
git add .
git status
git diff --cached --name-only
```

Confirma que no estén `.env`, `vendor/`, `node_modules/`, `public/assets/`, claves, registros de asistencia o respaldos privados. Un `.gitignore` no elimina archivos ya versionados: si detectas un secreto, detente, retíralo del índice y del historial según corresponda, y revócalo o rótalo.

```powershell
git commit -m "feat: version inicial"
git remote add origin https://github.com/TU_USUARIO/TU_PROYECTO.git
git push -u origin main
```

Si ya existe `origin`, revisa `git remote -v` antes de cambiarlo. Para conocer el estado posterior:

```powershell
git status
git log -1 --oneline
```

## 04 · Habilitar SSH en HostGator

En el portal del cliente, contacta al departamento de Hospedaje y solicita Shell Access. Para el Plan Negocios se confirmó Jailed Shell, sin permisos ROOT y puerto 2222. No hace falta contratar un VPS para este caso.

Mensaje sugerido: «Solicito habilitar SSH y SFTP para mi cuenta de hospedaje. Quiero desplegar aplicaciones PHP desde GitHub Actions. ¿Me confirman hostname, puerto, usuario y huella ED25519 del servidor, y las opciones de DocumentRoot?»

Desde PowerShell, sustituye usuario y host por los datos de cPanel:

```powershell
ssh -p 2222 USUARIO_CPANEL@HOST_SERVIDOR
```

En la primera conexión compara la huella SHA256 mostrada con la que obtengas de HostGator por un canal confiable. Acepta solo si coincide. Introduce la contraseña de cPanel cuando se solicite; no aparecen caracteres en pantalla. No desactives `StrictHostKeyChecking` para solucionar un error de identidad.

Una vez dentro del servidor, ejecuta este diagnóstico de solo lectura:

```bash
whoami
hostname
pwd
id
php -v
composer --version
git --version
node --version
npm --version
rsync --version | head -n 1
php -m
ls -d /opt/cpanel/ea-php*/root/usr/bin/php 2>/dev/null
```

Comprueba `PDO`, `pdo_mysql` y las extensiones que declare tu aplicación. Un `command not found` en Composer, Node o npm no impide el despliegue si se compila fuera del servidor. Usa `exit` para volver a Windows.

## 05 · Autenticación con claves ED25519

![Distribución de clave pública, clave privada, passphrase y known_hosts](assets/ssh.svg)

Genera un par exclusivo para el proyecto, fuera de la carpeta del repositorio. No sobrescribas un par existente.

```powershell
ssh-keygen -t ed25519 -C "mi-proyecto-deploy" -f "$env:USERPROFILE\.ssh\mi-proyecto-deploy"
```

Elige una passphrase larga y aleatoria (por ejemplo, seis palabras elegidas al azar mediante un gestor de contraseñas). No reutilices tu contraseña de cPanel. Guarda la frase de forma segura.

```powershell
Get-Content "$env:USERPROFILE\.ssh\mi-proyecto-deploy.pub" | Set-Clipboard
```

En cPanel: **Seguridad → Acceso a SSH → Administrar claves SSH → Importar clave**. Pega únicamente el archivo `.pub` en el campo público y deja los campos de clave privada y passphrase vacíos. Después entra en Administrar → Autorizar.

```powershell
ssh -i "$env:USERPROFILE\.ssh\mi-proyecto-deploy" -o IdentitiesOnly=yes -o PasswordAuthentication=no -o KbdInteractiveAuthentication=no -p 2222 USUARIO_CPANEL@HOST_SERVIDOR
```

Si solicita la passphrase y accedes, la autenticación por clave funciona. Una clave distinta por proyecto facilita revocarla, pero no aísla aplicaciones que comparten la misma cuenta de cPanel.

## 06 · Crear los Secrets de GitHub

En el repositorio privado: **Settings → Secrets and variables → Actions → New repository secret**. Crea seis entradas separadas. Usa el mismo hostname o IP en todas las pruebas.

| Name | Secret (valor) |
|---|---|
| `SSH_HOST` | Host o IP confirmada de tu servidor |
| `SSH_PORT` | `2222` para el plan compartido del piloto |
| `SSH_USER` | Usuario de cPanel |
| `SSH_PRIVATE_KEY` | Contenido completo de la clave privada, BEGIN a END |
| `SSH_PASSPHRASE` | Frase que protege la clave privada |
| `SSH_KNOWN_HOSTS` | Entrada completa de la clave pública del servidor verificada |

Copia la clave privada directamente al portapapeles, sin imprimirla:

```powershell
Get-Content "$env:USERPROFILE\.ssh\mi-proyecto-deploy" -Raw | Set-Clipboard
```

Pégala solo en `SSH_PRIVATE_KEY` y limpia el portapapeles después. Para `SSH_KNOWN_HOSTS`, sustituye `HOST_SERVIDOR` por el mismo valor de `SSH_HOST`:

```powershell
ssh-keygen -F "[HOST_SERVIDOR]:2222" -f "$env:USERPROFILE\.ssh\known_hosts" |
  Where-Object { $_ -and $_ -notmatch '^#' } |
  Set-Clipboard
```

Usa esta entrada únicamente tras verificar independientemente su huella; `known_hosts` no demuestra por sí solo la identidad. Si cambias host o puerto, revisa la entrada. Protege GitHub con 2FA y restringe quién puede editar workflows. La passphrase y la clave juntas permiten autenticarse; no las guardes en archivos del repositorio.

**Prueba remota:** descarga [test-connection.yml](templates/test-connection.yml), colócalo en `.github/workflows/` del repositorio privado y súbelo con Git. En Actions → Test HostGator SSH Connection → Run workflow → main. Debe aparecer `SSH CONNECTION SUCCESSFUL`. La prueba no publica archivos. Un primer éxito no garantiza que futuras conexiones no puedan ser bloqueadas por el proveedor.

## 07 · Configurar dominio y PHP en cPanel

![Separación de la raíz privada del proyecto y su directorio público](assets/directorios.svg)

En Dominios → Crear un dominio, selecciona Registered Domain. Ejemplo: `app.example.com`. Desmarca **Share document root**. En Document Root escribe `proyectos/mi-proyecto/public` si el formulario parte de tu directorio HOME.

El piloto permitió una raíz fuera de `public_html`. La ruta absoluta será similar a `/home4/USUARIO_CPANEL/proyectos/mi-proyecto/public`; confirma el HOME con `pwd` y la ruta final con cPanel. Si el plan no lo permite, mantén el código privado fuera de `public_html` y adapta el punto de entrada y el workflow antes de desplegar. No pongas toda la aplicación en una carpeta pública.

En MultiPHP Manager o el selector disponible, asigna PHP 8.3 al subdominio (versión elegida para este ejemplo). Verifica extensiones, DNS y certificado en SSL/TLS Status; ejecuta AutoSSL si está disponible. Activa Force HTTPS Redirect después de confirmar que HTTPS funciona.

## 08 · MySQL y configuración de producción

En cPanel → Database Wizard, crea una base y un usuario exclusivo con contraseña aleatoria. Asigna los privilegios de aplicación necesarios. Para el piloto bastaban SELECT, INSERT y UPDATE. Importa las tablas como administrador desde phpMyAdmin, seleccionando la base con prefijo de cPanel. No ejecutes `CREATE DATABASE` ni `USE` del SQL local sin adaptarlos. No abras Remote Database Access si PHP y MySQL están en el mismo hosting.

Ejemplo de tabla del piloto (no ejecuta migraciones automáticamente):

```sql
CREATE TABLE IF NOT EXISTS responses (
  token_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY,
  attendance ENUM('yes','maybe','no') NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);
```

En Administrador de archivos → Configuración → Mostrar archivos ocultos, crea `.env` **al lado de `public/`, no dentro**. Descarga [env.production.example](templates/env.production.example) como referencia. Sustituye los valores en el servidor; la contraseña real de MySQL va entre comillas simples si no contiene una comilla simple. Consulta el formato de phpdotenv si tu valor requiere escapes.

```dotenv
APP_ENV=production
APP_DEBUG=false
APP_URL=https://app.example.com
VITE_DEV=false
DB_HOST=localhost
DB_PORT=3306
DB_DATABASE=USUARIO_mi_base
DB_USERNAME=USUARIO_mi_usuario
DB_PASSWORD='REEMPLAZAR_EN_EL_SERVIDOR'
DB_CHARSET=utf8mb4
ADMIN_PASSWORD_HASH='REEMPLAZAR_CON_HASH'
```

Para el piloto, la contraseña administrativa es distinta a la de MySQL y la passphrase SSH. Genera su hash en la terminal local con `php tools/hash-password.php` (la entrada del script original es visible; úsalo en privado) y copia el hash entre comillas simples. En `/admin` se escribe la contraseña original, no el hash.

Desde SSH, ajusta y comprueba permisos sin imprimir el contenido:

```bash
cd ~/proyectos/mi-proyecto
chmod 600 .env
ls -l .env
test -r .env && echo 'Archivo legible'
```

Comprueba también que PHP web pueda leerlo. Evita permisos 777. Los datos reales permanecen en HostGator y nunca pasan por Pages ni Git.

## 09 · Preparar el workflow de despliegue

Descarga [deploy.yml](templates/deploy.yml). Copia el archivo a `.github/workflows/deploy.yml` **del proyecto PHP privado**, no al repositorio de documentación. En los ejemplos se mantienen los nombres del piloto para las comprobaciones específicas: adapta la consulta `responses`, el endpoint `/admin`, los assets y rutas si reutilizas el workflow en otro proyecto. Sustituye `DEPLOY_PATH` y `SITE_URL` con los valores confirmados por cPanel. Selecciona la versión PHP del sitio y alinea la del runner.

```text
mi-proyecto/
├── .github/workflows/
│   ├── test-connection.yml
│   └── deploy.yml
├── app/  config/  core/  routes/
├── resources/views/  resources/scss/  resources/js/
├── public/
│   ├── index.php  .htaccess
│   ├── assets/      # generados por Vite (ignorados por Git)
│   ├── img/         # imágenes estáticas versionadas
│   └── uploads/     # persistente, no se despliega
├── storage/  vendor/  .env
└── composer.json  composer.lock  package.json  package-lock.json
```

El workflow de referencia instala dependencias con Composer, verifica sintaxis PHP, ejecuta `npm ci` y `npm run build`, prepara una lista explícita de archivos y transfiere con rsync. `public/img/` se incluye si existe. No sube `.env`, logs, cache, uploads, `.git` ni `node_modules`. No usa `--delete`; archivos obsoletos pueden permanecer. No ejecuta migraciones SQL. Las acciones se referencian por etiquetas de versión, no SHA: antes de usarlo como estándar de producción, revisa y fija SHA inmutables de fuentes confiables.

```powershell
git add .github/workflows/
git commit -m "ci: preparar despliegue"
git push
```

## 10 · Simular, publicar y verificar

![Ciclo de despliegue manual: simulación, aprobación, publicación, verificación](assets/despliegue.svg)

1. En GitHub Actions selecciona el workflow de despliegue y **Run workflow**; elige `main`.
2. Deja `dry_run` marcado. Verifica el log: `DRY RUN SUCCESSFUL`. No debe ejecutarse el paso de endpoints públicos.
3. Revisa los archivos previstos y el destino. Respalda los archivos de la aplicación y exporta la base en phpMyAdmin a una ubicación privada antes de publicar; comprueba el respaldo.
4. Inicia una **nueva** ejecución y desmarca `dry_run`. Busca `PHP AND MYSQL CHECK SUCCESSFUL` y `DEPLOYMENT CHECKS SUCCESSFUL`.
5. Comprueba manualmente el sitio HTTPS y `/admin`; revisa CSS, JS, imagen, móvil, envío y modificación de respuestas, estadísticas y cierre de sesión. Si pruebas registros, elimina únicamente los de prueba de forma controlada.
6. Comprueba que `/.env`, `/.git/config`, `/config/database.php` y `/vendor/autoload.php` no expongan archivos (esperado 403/404). Un HTTP 200 de la página principal no demuestra que la autenticación sea segura.

El primer despliegue del piloto se confirmó visible en producción. Las pruebas completas, la recuperación y el despliegue automático son actividades adicionales. La simulación no garantiza permisos de escritura ni éxito de las comprobaciones posteriores.

## 11 · Actualizar una página existente

**Rutina diaria:** modifica archivos fuente en VS Code, ejecuta pruebas locales y sube el código.

```powershell
git status
git add resources/ public/img/ .github/workflows/
git diff --cached --name-only
git commit -m "feat: actualizar diseno"
git push
```

Ajusta la lista de `git add` a las carpetas que realmente cambiaste. En Actions inicia **Run workflow**, rama `main`, simulación marcada primero si hay cambios importantes; luego nueva ejecución sin simulación. Comprueba el sitio. **Re-run jobs repite el SHA original**, por lo que no incorpora commits nuevos.

Si solo cambias configuración como fecha u hora, edita el `.env` en HostGator; no requiere desplegar código. Los cambios de estructura SQL requieren una migración separada y respaldo. Para cambios CSS/JS no edites `public/assets/`: son artefactos generados.

## 12 · Solución de problemas frecuentes

| Síntoma | Qué revisar |
|---|---|
| `php.exe` bloqueado por Device Guard | Revisar Code Integrity 3077, firma y origen oficial de PHP; no desactivar protección sin evaluar el impacto. |
| `LF will be replaced by CRLF` | Advertencia, no error. Añadir `.gitattributes` y normalizar. |
| `main -> main (fetch first)` | Integrar cambios remotos; no usar push forzado. |
| `Permission denied (publickey)` | Clave pública autorizada, usuario, clave privada y passphrase correctos. |
| `Host key verification failed` | Comparar nueva huella con soporte; revisar `SSH_KNOWN_HOSTS`. |
| `cp: cannot stat 'public/img'` | Confirmar ruta, que Git la versiona y que ejecutas un workflow nuevo. |
| Imagen 404 | `resources/img/` no es público; usar `public/img/` o pipeline de imágenes. |
| Imagen enorme o estilos viejos | Verificar la clase y el CSS en Network; probar URL versionada. |
| HTTP 500 | Revisar error_log en privado, PHP web, `.env`, PDO y `vendor/autoload.php`. |

**Git rechazó el push:**

```powershell
git fetch origin
git log --oneline --left-right HEAD...origin/main
git pull --rebase origin main
git push
```

Si hay conflicto, resuelve los archivos, usa `git add` y `git rebase --continue`; para cancelar el rebase, `git rebase --abort`. No ejecutes `git push` hasta que termine el rebase.

**Imagen estática:** guarda la imagen en `public/img/amigos.png`, versiona esa ruta y referencia `/img/amigos.png` desde PHP. `public/assets/` se ignora y Vite lo limpia al compilar. Conserva las fuentes en `resources/img/` si luego quieres optimizarlas.

```powershell
git fetch origin
git ls-tree -r --name-only origin/main -- public/img/
```

**Caché de estilos:** en el piloto se comprobó que una URL nueva aplicaba CSS actualizado. Para `resources/views/layouts/main.php`, en la rama de recursos compilados:

```php
<link rel="stylesheet" href="/assets/css/app.css?v=<?= filemtime(dirname(__DIR__, 3) . '/public/assets/css/app.css') ?>">
<script type="module" src="/assets/js/app.js?v=<?= filemtime(dirname(__DIR__, 3) . '/public/assets/js/app.js') ?>"></script>
```

Esta técnica presupone que los archivos existen y que la caché distingue query strings. No uses `Date.now()` permanentemente; inutiliza el beneficio de la caché. A largo plazo usa hashes de contenido y manifest de Vite. Verifica con F12 → Network → app.css, la respuesta CSS y los estilos calculados del elemento.

## 13 · Automatización y recuperación

El piloto funciona con `workflow_dispatch`: el push actualiza GitHub y el workflow manual actualiza HostGator. No habilites `push` automático hasta validar el sitio, proteger la rama y probar restauración. Cuando estés listo, conserva la simulación manual y adapta **todas** las condiciones dependientes del input para distinguir eventos; no basta con añadir `push` al YAML.

Ejemplo de disparador futuro (no aplicado en la plantilla entregada):

```yaml
on:
  push:
    branches: [main]
  workflow_dispatch:
    inputs:
      dry_run:
        type: boolean
        default: true
        required: true
```

Define `DRY_RUN` explícitamente: `${{ github.event_name == 'workflow_dispatch' && inputs.dry_run }}` y utiliza la misma lógica para decidir si ejecutar validaciones HTTPS. Protege `main`, revisa cambios y evita desplegar en paralelo.

Si un despliegue falla tras transferir archivos, puede haber cambios parciales. Revisa el log antes de repetir; restaura el respaldo privado o revierte el commit problemático con `git revert` y publica un nuevo commit. Esto no elimina por sí solo archivos sobrantes ni revierte la base de datos. No borres la carpeta de producción completa ni uses `rsync --delete` sin un plan. Pendientes de TemplateWeb: rollback probado, releases atómicos, SHA de acciones, optimización WebP con Sharp y manifest de Vite.

## 14 · Publicar este manual en GitHub Pages

Este repositorio es **solo documentación estática** (HTML, CSS, JS, SVG y ejemplos). No necesita PHP, Vite, Composer, MySQL ni Secrets. Los archivos YAML están en `templates/` y son inactivos en Pages.

1. Descomprime el ZIP. Crea un repositorio independiente, por ejemplo `kryptodevstudio-docs`. En GitHub Free, Pages requiere un repositorio público; no conviertas en público el proyecto PHP. Aunque el plan permita Pages desde repositorios privados, el sitio generalmente sigue siendo público.
2. Abre la carpeta descomprimida (la que contiene `index.html`) en VS Code. Inicializa Git y publica el contenido:

```powershell
git init -b main
git add .
git status
git commit -m "docs: publicar manual de despliegue"
git remote add origin https://github.com/TU_USUARIO/kryptodevstudio-docs.git
git push -u origin main
```

3. En GitHub → Settings → Pages → Build and deployment, elige **Deploy from a branch**, `main`, `/(root)` y Save.
4. Cuando Pages indique que se publicó, abre la URL que proporciona: `https://TU_USUARIO.github.io/kryptodevstudio-docs/`.
5. Para actualizar la documentación, modifica `README.md` e `index.html` de forma consistente (o regenera el HTML con el script opcional incluido), realiza commit y push. GitHub Pages actualizará este sitio independientemente de HostGator.

Para vista local del manual, abre `index.html` directamente o ejecuta `python -m http.server 8080` desde su carpeta y visita http://localhost:8080. El buscador, botones de copia y tema funcionan sin librerías remotas. Para regenerar desde Markdown: instala `mistune` en un entorno Python y ejecuta `python build_docs.py` (opcional; el HTML ya está incluido).

## 15 · Referencias y alcance

- [GitHub Pages: fuente de publicación](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
- [GitHub Pages: crear un sitio](https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-github-pages-site)
- [GitHub Actions: reejecutar workflows](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/re-run-workflows-and-jobs)
- [GitHub Actions: uso de Secrets](https://docs.github.com/en/actions/security-for-github-actions/security-guides/using-secrets-in-github-actions)
- [HostGator: habilitar SSH](https://soporte.hostgator.mx/hc/es-419/articles/28440994540947-C%C3%B3mo-habilitar-el-acceso-SSH-en-el-plan-de-hosting)
- [HostGator: conexión SSH](https://soporte.hostgator.mx/hc/es-419/articles/28443752291091-C%C3%B3mo-acceder-al-SSH)
- [HostGator: claves SSH](https://soporte.hostgator.mx/hc/es-419/articles/28443808000915-C%C3%B3mo-generar-claves-de-acceso-SSH-en-cPanel)
- [Git: gitattributes](https://git-scm.com/docs/gitattributes) · [Vite: static assets](https://vite.dev/guide/assets) · [rsync: manual](https://download.samba.org/pub/rsync/rsync.1)

Base del manual: README de TemplateWeb, código original de Invitación Jalisco, `deploy.yml`, `deploy(2).yml` y las comprobaciones compartidas durante el piloto. Los ejemplos de workflows fueron adaptados y anonimizados; no se han ejecutado contra un servidor desde este paquete. Las funciones de cPanel y las versiones disponibles pueden cambiar. Este manual no sustituye una auditoría ni un respaldo probado.
