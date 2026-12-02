# lgtv — referência de comandos

## `lgtv.py`

| Comando | Efeito |
| --- | --- |
| `discover` | SSDP M-SEARCH → IP da TV LG (ou "não encontrado") |
| `list` | TVs registradas (`*` = ativa) |
| `pair --host <IP> --label "<nome>"` | pareia (prompt na TV) e registra |
| `use <nome>` | define a TV ativa |
| `remove <nome>` | remove do registro |
| `state` | estado (Active / Screen Off / …) |
| `on` / `off` | WoL (magic packet) / SSAP turnOff |
| `volume` / `volume-set <n>` / `mute` / `unmute` | áudio |
| `inputs` / `input <ID>` | entradas externas |
| `apps` / `launch <id>` / `close <id>` / `foreground` | apps |
| `info` | system info + soundOutput |
| `key <NAME>` | botão do Magic Remote |
| `move <dx> <dy>` / `click` / `scroll <dx> <dy>` | ponteiro |
| `raw <uri> ['<json>']` | requisição SSAP crua |

Flags comuns: `--tv <nome>`, `--host <IP>`, `--mac <MAC>`.

## `tv_touchpad.py`

| Flag | Efeito |
| --- | --- |
| (nenhuma) | 1 dedo = move, tap/físico = click, 2 dedos = scroll; grab do cursor |
| `--no-grab` | não congela o cursor local (recomendado em uso paralelo) |
| `--device /dev/input/eventN` | força o dispositivo (senão autodetecta "touchpad") |
| `--tv <nome>` | mira outra TV |

Requer acesso a `/dev/input/eventX` (root, grupo `input` + relogin, ou udev/ACL).
Ctrl+C libera o grab.

## Registro

`~/.config/lgtv/tvs.json`:

```json
{"default": "sala", "tvs": {"sala": {"label": "Sala", "host": "192.168.0.10", "mac": "aa:bb:...", "client-key": "..."}}}
```

Não edite à mão: `pair`/`use`/`remove` mantêm o formato e o IP.
