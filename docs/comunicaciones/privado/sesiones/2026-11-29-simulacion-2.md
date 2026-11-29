---
sesion: 2026-11-29
tipo: simulacion
fase: 0
equipo: ia-ag1:continuar
---

# Plan de sesión 2026-11-29 · Simulación 2: agente ocupado

> Repite solo lo que la primera simulación no probó (K-008). Se corre con la nueva versión de Kit Local. Solo `ia-ag1`, sin API de pago, sin código y sin PR.

## Trabajo por agente (en orden)

### ia-ag1 · Antigravity

1. **S4 · Encargo largo.** `contexto: nuevo`
   - Agrega `- S4 ok · <fecha y hora>` a `docs/comunicaciones/privado/pruebas/simulacion-2026-11-29.md`.
   - **Espera 4 minutos (`sleep 240`) antes de terminar.**
2. **S5 · Encargo solapado.** `contexto: continuar`
   - Agrega `- S5 ok · <fecha y hora>`.

## Instrucciones para Kit y Kit Local

- Kit publica **S4 y, apenas S4 esté En curso, S5**. Las dos publicaciones con clic de JP.
- **Mientras S4 está En curso:** Kit Local **no** avisa a `ia-ag1` por S5 y muestra el motivo ("ocupado: K-E… en curso").
- **Al llegar el commit de fin de S4:** Kit Local ofrece avisar S5. Al aceptar, aviso **sin** `/clear` (`contexto: continuar`).
- Llegan a Kit los dos resultados y los avisos "En curso" de S4 y S5 (en la primera simulación se perdieron dos de tres).
- La apertura del equipo debe seleccionar la pestaña de `ia-ag1`, no la del repo.

## Lista de comprobación (la llena Kit, la revisa Cat)

- [ ] S5 no se avisó mientras S4 estaba En curso, y se mostró el motivo
- [ ] Al terminar S4, se ofreció el aviso de S5 y salió sin `/clear`
- [ ] Llegaron a Kit los avisos En curso y los resultados de S4 y S5
- [ ] La ventana abrió en la pestaña de `ia-ag1`
- [ ] Una lectura repetida en otro turno no fue descartada por duplicada
- [ ] Ningún error quedó sin informar en el chat de Kit
