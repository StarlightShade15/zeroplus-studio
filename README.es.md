# Zeroplus Studio

[English](README.en.md) · [Français](README.md) · [Español](README.es.md) · [Русский](README.ru.md) · [简体中文](README.zh.md)

Configura el mando **Steelplay / Lexip Metaltech Slim Pack JVAMUL00153** con receptor USB **0c12:0e19**. Comprueba los botones en directo y aplica perfiles en Linux. HID-BPF separa los gatillos de la palanca derecha sin modificar el firmware.

## Instalar con doble clic

[**Descargar Zeroplus Studio 1.0.0 para Linux de 64 bits (.deb)**](https://github.com/StarlightShade15/zeroplus-studio/releases/download/v1.0.0/zeroplus-studio_1.0.0_amd64.deb) · [SHA-256](https://github.com/StarlightShade15/zeroplus-studio/releases/download/v1.0.0/zeroplus-studio_1.0.0_amd64.deb.sha256)

1. En Linux Mint 22 o Ubuntu 24.04 **amd64**, descarga el paquete y haz doble clic. Si se abre como archivo comprimido, usa **Abrir con → Instalador de paquetes**.
2. Pulsa **Instalar** y autentícate. Mantén la conexión a Internet para las dependencias. El filtro HID-BPF ya está compilado. Puedes conectar el receptor después.
3. Abre **Zeroplus Studio** desde el menú, pulsa **Options + Home** y prueba **Cruz**. Continúa en la sección 4.

El núcleo necesita HID-BPF con struct_ops y BTF. El paquete permite el acceso a la cuenta local activa de `seat0`. Retira la instalación manual anterior con su desinstalador. Las secciones 2, 3 y 8 describen la versión desde el código fuente. Para desinstalar el paquete usa el gestor de software o `sudo apt remove zeroplus-studio`. Los perfiles personales se conservan.

![Zeroplus Studio · FPS](docs/es-0.png)

## 1. Compatibilidad y preparación

Proyecto comunitario experimental para **Linux x86-64** con systemd, udev, GTK 3 y HID-BPF con struct_ops. El mando se probó en Linux Mint 22.3 con el núcleo 7.0.0-44-generic. El instalador se probó mediante simulación. Falta comprobar una instalación limpia en otro PC.

1. Cierra Steam y los juegos. Conecta un solo receptor. El cable sirve para cargar el mando.
2. Pulsa **Options + Home (PS)** para activar el modo PC y después **Cruz**. Linux puede detectar el receptor con el mando en reposo.
3. Comprueba los datos siguientes. Se requiere `hid-generic`, las tres opciones del núcleo en `y` y un descriptor idéntico. Otras revisiones requieren verificación independiente.

```bash
uname -r
lsusb -d 0c12:0e19
grep -E '^CONFIG_(HID_BPF|BPF_SYSCALL|DEBUG_INFO_BTF)=' /boot/config-$(uname -r)
ls -l /sys/bus/hid/devices/0003:0C12:0E19.*/driver
test -r /sys/kernel/btf/vmlinux && echo BTF-OK
stat -f -c %T /sys/fs/bpf
```

## 2. Instalación en Linux Mint o Ubuntu

Usa la cuenta de escritorio que ejecutará Studio. El paquete de herramientas debe corresponder al núcleo en uso. Si tu distribución ofrece `bpftool` por separado, instala el paquete equivalente. Instala `fonts-noto-cjk` para mostrar caracteres chinos si hace falta.

```bash
sudo apt update
sudo apt install git build-essential clang python3 python3-gi python3-gi-cairo python3-cairo python3-libevdev gir1.2-gtk-3.0 libbpf1 desktop-file-utils xdg-user-dirs usbutils evtest
sudo apt install linux-tools-common "linux-tools-$(uname -r)"
bpftool version
```

Revisa los scripts antes de ejecutarlos. `check.sh` compila el filtro y hace pruebas sin cambiar servicios. `install.sh` repite las pruebas y solicita sudo para el servicio. Ejecútalo **sin sudo**. Si detecta una instalación o un lanzador anteriores, utiliza primero las instrucciones de desinstalación de esa versión.

```bash
git clone https://github.com/StarlightShade15/zeroplus-studio.git
cd zeroplus-studio
cmp backend/original.bin /sys/bus/hid/devices/0003:0C12:0E19.*/report_descriptor
./check.sh
./install.sh
```

## 3. Primer inicio e idioma

Abre **Zeroplus Studio** desde el menú o permite ejecutar el acceso directo del escritorio. En **⋮** junto al perfil elige **Idioma** y reinicia la aplicación. Inicialmente usa el idioma del sistema o inglés. Se conservan los nombres de los perfiles.

### Inicio y verificación

```bash
systemctl is-active zeroplus-studio.socket zeroplus-effects.socket zeroplus-effects.service
systemctl status 'zeroplus-p4@*.service' --no-pager
cmp backend/fixed.bin /sys/bus/hid/devices/0003:0C12:0E19.*/report_descriptor
/usr/bin/python3 -EsB "$HOME/.local/share/zeroplus-studio/studio.py"
```

```bash
ZEROPLUS_LANG=es /usr/bin/python3 -EsB "$HOME/.local/share/zeroplus-studio/studio.py"
```

## 4. Crear un perfil y ajustar los controles

1. Selecciona **FPS → Nuevo** y nombra la copia. **Guardar** escribe en disco. **Aplicar** guarda y activa el perfil en Linux incluso después de cerrar. Atajos Ctrl+N, Ctrl+S y Ctrl+Intro.
2. **Gatillos** — Para disparar al instante, usa Instantáneo con umbral del 0 %. L2 y R2 alcanzan el 100 % con la primera señal positiva. Para acelerar gradualmente, usa **Carreras** y ajusta los dos umbrales de cada gatillo.
3. **Palancas** — Aumenta la zona muerta hasta evitar movimientos en reposo. Empieza con sensibilidad del 100 %. Invierte X o Y si hace falta.
4. **Botones** — Pulsa un control del dibujo y elige su destino para intercambiar ambos. Usa **Restaurar botones** y **Aplicar** para recuperar las asignaciones.
5. Los indicadores muestran los eventos de Linux. La luz del dibujo es una vista previa. Las capturas usan entradas simuladas.

## 5. Iluminación y vibración

![Zeroplus Studio · LED](docs/es-3.png)

- **Efectos → LED** — Pulsa un color o **Ciclo RGB** para probar cuatro segundos. Elige entre 1 y 45 ciclos/min y aplica. A 5 ciclos/min cada vuelta dura 12 segundos. La transición sinusoidal puede verse escalonada. El mando puede ignorar niveles de brillo o cambiar los tonos. Falta confirmar físicamente la luz tras la última restauración.
- **Probar colores** mantiene el color hasta la siguiente selección. Sin cambios puede dejar el último color encendido.
- **Vibración** — Ajusta y prueba los motores por separado y juntos. En **Vibrar al pulsar** elige R2, por ejemplo, configura 160 ms y aplica. Cada pulsación genera un impulso independiente de la respuesta de fuerza nativa de los juegos.
- Si no responde, verifica el modo PC y el dibujo. Prueba **Ajustes USB → Separado · USB**. Un envío correcto no confirma la respuesta física.

## 6. Validación en Linux y juegos

Con las asignaciones originales, ejecuta `evtest` y elige **ZEROPLUS P4 Wireless Controller**. Prueba cada control por separado volviendo al centro. Mantén R1, pulsa R2 y suéltalos por separado. Ninguno debe mover la palanca derecha. Puede haber pequeñas variaciones en reposo.

```bash
evtest
```

| Control | Evento de Linux |
|---|---|
| R1 | `BTN_TR` (311) |
| R2 | `BTN_TR2` (313) + `ABS_RZ` (5) |
| Palanca derecha X | `ABS_RX` (3) |
| Palanca derecha Y | `ABS_RY` (4) |
| L1 | `BTN_TL` (310) |
| L2 | `BTN_TL2` (312) + `ABS_Z` (2) |
| □ | `BTN_WEST` (308) |
| △ | `BTN_NORTH` (307) |

Si el juego intercambia Cuadrado y Triángulo pese a eventos correctos, prueba el lanzador SDL con la ruta real del juego. El archivo usa el GUID medido **después** de la corrección. Algunos juegos usan otro GUID o ignoran la variable. Comprueba la prueba de entradas de Steam y compara Steam Input activado y desactivado para ese juego. El instalador conserva la configuración de Steam.

```bash
./with-sdl.sh /path/to/game
```

## 7. Diagnóstico y copia de seguridad

- **Receptor detectado** indica que Linux ve el adaptador. **Mando activo** significa que llegó una entrada en los últimos 30 segundos. Si el dibujo no responde, prueba Options + Home, Cruz y vuelve a conectar el receptor.
- Consulta los servicios y registros. Después de cambiar el núcleo comprueba BTF, HID-BPF y bpftool. No omitas la comprobación del descriptor. Para errores de evdev revisa la sesión gráfica local y los permisos ACL.
- Cierra Studio para copiar o restaurar `~/.config/zeroplus-studio/profils.json`. El servicio mantiene los valores activos en `/var/lib/zeroplus-studio`. Selecciona y aplica el perfil restaurado.

```bash
journalctl -b -u 'zeroplus-p4@*.service' -u 'zeroplus-studio@*.service' -u zeroplus-effects.service -n 50 --no-pager
cp -i ~/.config/zeroplus-studio/profils.json ~/zeroplus-profiles-backup.json
```

## 8. Desinstalación y actualización

Cierra Studio y los juegos. Ejecuta la desinstalación desde el repositorio con la cuenta de instalación. Se eliminan las unidades y la regla udev, se archivan la aplicación y el estado del servicio y se conservan los perfiles. Reconecta el receptor. Para actualizar, desinstala primero e instala la versión nueva.

```bash
./install.sh remove
```

## 9. Arquitectura y pruebas

El filtro de `backend/studio.bpf.c` cambia el descriptor de 160 a 184 bytes. `backend/filter.h` transforma las entradas. Los servicios locales procesan 32 bytes de perfil y 13 bytes de efectos. En instalaciones manuales, los sockets de `/run` se limitan a la cuenta de instalación. El perfil afecta a las aplicaciones de Linux que usan el mando. Prueba los idiomas y pestañas con entradas simuladas en una sesión gráfica.

```bash
for lang in en fr es ru zh; do ZEROPLUS_LANG=$lang /usr/bin/python3 -B test_ui.py; done
```
