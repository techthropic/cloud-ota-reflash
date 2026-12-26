# cloud-ota-reflash

**[English](README.md)** · Español

**Pon tu propio firmware en un dispositivo IoT de nube interceptando su actualización
por aire (OTA) — sin soldar y sin abrir la carcasa.** En vez de pelear con la nube del
fabricante, dejas que la nube ordene la actualización e interceptas solo la descarga,
sirviéndole al aparato tu propio binario (por ejemplo [ESPHome](https://esphome.io)) en
lugar del del fabricante. El aparato se reflashea solo y vuelve 100% local.

![Diagrama: la nube del fabricante ordena una actualización; el aparato pide actualizarse y baja su firmware por HTTP; tu router redirige esa descarga a tu propio servidor OTA y bloquea el firmware genuino, así que lo que instala el aparato es tu imagen.](docs/method.svg)

Validado de punta a punta en un purificador de aire **Levoit Core 300S** (nube VeSync):
convertido en un nodo ESPHome con 20 entidades en Home Assistant, sin nube y sin abrirlo
jamás. El relato completo está en [`cases/levoit-core300s/`](cases/levoit-core300s/README.md).

> Esto es interoperabilidad / derecho a reparar, para **un aparato que es tuyo**. Solo
> funciona donde el firmware **no tiene firma ni Secure Boot** que vencer — se apoya en
> su ausencia, no los rompe. Lee primero
> [`docs/preconditions-and-safety.md`](docs/preconditions-and-safety.md).

## ¿Es esto lo que buscas?

- Tienes un **purificador de aire Levoit / Etekcity** (de los que usan la app **VeSync**,
  por ejemplo el **Core 300S**, también escrito "Core 300 S" o "Core300S") y quieres que
  siga funcionando **sin la nube y sin la app** — en **Home Assistant** o en tu propio
  MQTT — **sin abrirlo ni soldar**.
- En general: tienes un **dispositivo IoT de nube con ESP32** cuyo firmware baja por HTTP
  plano y no está firmado, y quieres ponerle tu propio firmware.

**Lo que esto NO es:** no es un hackeo de tu cuenta VeSync; no sirve con firmware
firmado; y no conserva el firmware original (conservarlo exige abrir el aparato — ver el
caso Levoit para esa alternativa). "Core 300S" aquí es el purificador Levoit, no otro
producto con nombre parecido.

> **Estado: beta.** Validado en exactamente **una** unidad (un Core 300S, región US) por
> el autor. Las demás filas de la tabla de abajo son razonamiento, no resultados:
> trátalas como no probadas.

## Por qué existe

El proyecto ESPHome [`tuct/levoit`](https://github.com/tuct/levoit), que se mantiene al
día, ya libera estos purificadores de la nube — pero su primer flasheo exige **abrir el
equipo y soldar un header serie**. Este proyecto documenta la ruta que evita eso: un
**primer flasheo sin soldar, por aire**, interceptando la descarga del OTA de la nube.
Es al OTA del firmware lo que
[`tuya-convert`](https://github.com/ct-Open-Source/tuya-convert) es al flujo de
aprovisionamiento.

## Cómo funciona (en un dibujo)

```
   nube    ──"hay actualización"──▶  aparato
   aparato ──MQTT: "ok, actualizo"─▶ nube
   aparato ──HTTP GET firmware─────▶ [ TU router: redirige el :80 ]
                                        │
                                        ▼
                                    tu servidor OTA  ──tu imagen ESPHome──▶ aparato
   el aparato se reflashea, reinicia, suelta la nube y levanta su propio AP → lo adoptas en local
```

Lo único que reemplazas es la descarga del firmware genuino. La nube sigue dando la
orden; nunca tocas la firma (no hay ninguna que tocar).

## Inicio rápido

```bash
pip install pyvesync        # para los scripts de consulta/disparo contra la nube
# 0. reconocimiento
export VESYNC_USERNAME='tu@example.com' VESYNC_PASSWORD='...' VESYNC_COUNTRY='US'
./scripts/query_device_info.py
# 1. ¿hay una actualización pendiente?
./scripts/query_firmware.py            # busca el plugin con isMainFw: true
# 2. descarga el OTA genuino (desde FUERA de la trampa) y envuelve tu imagen
curl -s -o genuino.bin "<latestVersionUrl del paso 1>"
./scripts/wrap_with_genuine_header.py genuino.bin firmware.ota.bin salida.bin
# 3. sírvelo + monta la trampa en el router (ver docs/router-trap.md)
./scripts/serve_ota.py --bind 0.0.0.0 --port 18080 --file salida.bin
# 4. pulsa "Actualizar" en la app oficial  → el aparato baja TU imagen
```

Paso a paso, con las trampas que nos costaron tiempo:
[`docs/method.md`](docs/method.md) (en inglés).

## Documentación

| Documento | Qué |
|---|---|
| [`docs/method.md`](docs/method.md) | El paso a paso completo y las lecciones |
| [`docs/router-trap.md`](docs/router-trap.md) | La trampa NAT (pfSense + nftables), acotada a un solo aparato |
| [`docs/preconditions-and-safety.md`](docs/preconditions-and-safety.md) | Cuándo aplica, qué lo deja inservible, encuadre legal/ético |
| [`cases/levoit-core300s/`](cases/levoit-core300s/README.md) | El caso validado, la config y notas de protocolo |
| [`scripts/`](scripts/) | Los scripts de consulta/disparo + envoltura + servidor |

## Probados y por probar

Leyenda: ✅ probado en mano · ❓ por probar (plausible, sin intentar) · ❓ solo indicios.

| Dispositivo | Nube | MCU | Estado | Base |
|---|---|---|---|---|
| Levoit Core 300S (US) | VeSync | ESP32-SOLO-1C | ✅ probado en mano | [write-up del caso](cases/levoit-core300s/README.md) |
| Levoit Core 200S / 400S / 600S | VeSync | variantes de ESP32 | ❓ por probar | misma familia `tuct/levoit`; offsets del header OTA sin verificar |
| Otros VeSync / Etekcity con ESP32 | VeSync | ESP32 | ❓ por probar | solo si cumplen las precondiciones |
| Otras marcas, OTA por HTTP plano y sin firma | — | ESP32 | ❓ solo indicios | porta la API + el header; la estructura es la misma |

**¿Lo probaste con otro aparato?** [Cuéntanoslo con la plantilla de reporte →](REPORT.md)
— funcione o no, y esté o no tu modelo en la tabla. Por favor **no** incluyas ninguna
copia del binario de firmware del fabricante (ver [Créditos](CREDITS.md)).

## Créditos y trabajo previo

Construido sobre el trabajo de otros — ver [`CREDITS.md`](CREDITS.md). En resumen: la
lógica del aparato es el componente ESPHome
[`tuct/levoit`](https://github.com/tuct/levoit); varios scripts derivan de
[`nico202/levoit-core300s-ota-wifi-flash`](https://github.com/nico202/levoit-core300s-ota-wifi-flash)
(MIT); la idea de "escapar de la nube IoT sin soldar" tiene precedente en
[`tuya-convert`](https://github.com/ct-Open-Source/tuya-convert) y
[`tuya-cloudcutter`](https://github.com/tuya-cloudcutter/tuya-cloudcutter). Nuestro
aporte es el método del header byte-idéntico (`wrap_with_genuine_header.py`) y las
lecciones de "disparar desde la app, no por la API" y "mide los bytes".

## Quién lo hace

> El purificador nunca necesitó internet para limpiar el aire. La nube solo decidía quién
> lo controlaba.

¿Quién controla algo que ya es tuyo? Es una de las preguntas de **Techthropic**, un canal
documental sobre cómo la tecnología transforma la cultura, el poder, la economía y la vida
diaria. Los primeros documentales están en camino:
**[suscríbete en YouTube para ver el primero](https://www.youtube.com/@Techthropic)**.

También en [Instagram](https://www.instagram.com/techthropic) ·
[TikTok](https://www.tiktok.com/@techthropic) · [X](https://x.com/techthropic).

## Licencia

Código bajo [MIT](LICENSE). La documentación (`docs/` y los write-ups de casos) bajo
[CC BY-SA 4.0](docs/LICENSE-docs.md). Los scripts de terceros conservan su licencia
([`scripts/LICENSE-nico202`](scripts/LICENSE-nico202)). El firmware del fabricante **no**
se incluye y no es nuestro para licenciarlo.

La ingeniería inversa y la documentación las hizo una persona con la ayuda de un
asistente de IA (Claude).
