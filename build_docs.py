"""Regenera index.html desde README.md. Requiere Python 3 y mistune 3."""
from pathlib import Path
from html import escape
import re
import mistune

root = Path(__file__).resolve().parent
source = (root / 'README.md').read_text(encoding='utf-8')
parts = re.split(r'^## (.+)$', source, flags=re.M)
render = mistune.create_markdown(escape=True, plugins=['table'])
intro = re.sub(r'^# .+\n', '', parts[0], count=1)
sections = []
nav = []
for title, body in zip(parts[1::2], parts[2::2]):
    number, label = title.split(' · ', 1)
    ident = 'cap-' + number
    nav.append(f'<a href="#{ident}"><span>{escape(number)}</span>{escape(label)}</a>')
    sections.append(f'<section class="chapter" id="{ident}"><div class="chapter-heading"><span class="chapter-number">{escape(number)}</span><h2>{escape(label)}</h2></div>{render(body)}</section>')
page = '''<!doctype html>
<html lang="es-MX" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="Manual de despliegue PHP desde Visual Studio Code a GitHub y HostGator mediante CI/CD.">
<meta name="color-scheme" content="light dark">
<title>Manual CI/CD | KryptoDevStudio</title>
<link rel="icon" type="image/svg+xml" href="assets/favicon.svg">
<link rel="stylesheet" href="assets/style.css">
<script src="assets/app.js" defer></script>
</head>
<body>
<a class="skip" href="#contenido">Ir al contenido</a>
<header class="topbar">
  <a href="#inicio" class="brand"><span class="mark" aria-hidden="true">&lt;/&gt;</span><span>KryptoDevStudio<small>DOCUMENTACIÓN TÉCNICA</small></span></a>
  <div class="top-actions"><a class="readme-link" href="README.md">README.md</a><button id="theme" type="button" aria-label="Cambiar tema" title="Cambiar tema">Tema oscuro</button><button id="menu" type="button" aria-controls="sidebar" aria-expanded="false">Índice</button></div>
</header>
<div class="layout" id="inicio">
<aside class="sidebar" id="sidebar">
  <div class="sidebar-content"><p class="side-label">GUÍA DE IMPLEMENTACIÓN</p><label class="search-label" for="search">Buscar en el manual</label><input id="search" type="search" placeholder="Ej. SSH, caché, MySQL" autocomplete="off"><p id="search-status" role="status" aria-live="polite"></p><nav id="nav" aria-label="Capítulos">__NAV__</nav><div class="side-note">v1.0 · Diciembre 2026<br>Guía independiente del hosting.</div></div>
</aside>
<main id="contenido">
<div class="hero"><div class="kicker">MANUAL DE OPERACIONES / 01</div><h1>Del código<br> a producción<span>.</span></h1><p class="hero-deck">Conecta tu entorno local con GitHub y HostGator mediante un flujo seguro y repetible.</p><div class="tags"><span>PHP</span><span>Git</span><span>GitHub Actions</span><span>SSH + rsync</span><span>cPanel</span></div><div class="hero-links"><a class="primary" href="#cap-02">Empezar la guía</a><a href="#cap-11">Actualizar un proyecto →</a></div></div>
<div class="intro">__INTRO__</div>
<section class="quicklinks" aria-label="Archivos y accesos rápidos"><h2>Recursos de trabajo</h2><div class="quick-grid"><a href="templates/test-connection.yml" download><small>01 / SSH</small><strong>test-connection.yml</strong><span>Comprobar conectividad ↓</span></a><a href="templates/deploy.yml" download><small>02 / CI/CD</small><strong>deploy.yml</strong><span>Simular y publicar ↓</span></a><a href="templates/env.production.example" download><small>03 / CONFIG</small><strong>env.production.example</strong><span>Configurar producción ↓</span></a></div></section>
<section class="checklist" aria-labelledby="check-title"><div class="check-head"><h2 id="check-title">Checklist de implementación</h2><span id="progress-count">0 / 8</span></div><progress id="progress" max="8" value="0"></progress><div class="check-grid">__CHECKS__</div><div class="check-foot"><small>Avance guardado únicamente en este navegador.</small><button id="reset-checks" type="button">Reiniciar</button></div></section>
<p id="no-results" hidden>No se encontraron capítulos. Prueba otra palabra.</p>
__SECTIONS__
<footer><p>KryptoDevStudio · Manual de despliegue v1.0</p><a href="#inicio">Volver al inicio ↑</a></footer>
</main></div><div id="toast" role="status" aria-live="polite"></div>
</body></html>'''
checks = ['Proyecto local y lockfiles', 'Repositorio privado', 'SSH y clave autorizada', 'Secrets y prueba de Actions', 'DocumentRoot y HTTPS', 'MySQL y .env privado', 'Simulación y respaldo', 'Publicación y pruebas']
check_html = ''.join(f'<label><input type="checkbox" data-check="{i}"><span>{escape(c)}</span></label>' for i,c in enumerate(checks))
page = page.replace('__NAV__','\n'.join(nav)).replace('__INTRO__',render(intro)).replace('__SECTIONS__','\n'.join(sections)).replace('__CHECKS__',check_html)
(root / 'index.html').write_text(page, encoding='utf-8')
print('index.html generado')
