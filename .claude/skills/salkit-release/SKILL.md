---
name: salkit-release
description: Prepara una nueva versión de salkit en Sal.toml; al fusionar en main, el CI pasa las pruebas y crea el tag ligero y la release automáticamente.
---

# Release de salkit

`sal fetch` resuelve versiones contra tags ligeros `vX.Y.Z`. El workflow Tests llama al workflow Release exclusivamente en un push a main y después de superar todas las pruebas. No se publica desde un PR ni empujando un tag manualmente.

## Elegir versión (semver, 0.x)

- Parche `0.x.y`: correcciones compatibles.
- Minor `0.x.0`: funciones nuevas o cambios incompatibles.
- Sufijo SemVer (`0.3.0-rc.1`): prerelease.

## Pasos

1. Comprueba los tags y releases publicados y elige una versión superior.
2. Actualiza `[package].version` en Sal.toml dentro del PR correspondiente.
3. Comprueba el CI del SHA del PR. No fusiones sin autorización.
4. Tras la fusión, comprueba el CI de push a main para el SHA exacto: primero test, después release.
5. Comprueba que existen el tag ligero y la release, y que el tag apunta al SHA probado. No crees tags ni releases manualmente.

La publicación es idempotente para versiones ya publicadas. Una versión pendiente tras un CI fallido se puede publicar con un push posterior que pase las pruebas. Si ya existe un tag sin release, se recupera únicamente si apunta al SHA probado; ante un conflicto, no se mueve el tag y se investiga el fallo.
