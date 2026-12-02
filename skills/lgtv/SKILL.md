---
name: lgtv
description: Controle de TVs LG webOS (multi-TV): TV ativa, descobrir/parear, ligar/desligar (WoL), volume, mudo, HDMI, apps, canais, botões e ponteiro/touchpad do Magic Remote. Use em qualquer tarefa com TV LG webOS. Palavras-chave: conectar TV, SSDP, parear, ligar/desligar TV, volume, mudo, HDMI, abrir app, netflix, youtube, magic remote, cursor, touchpad.
---

# LGTV — TV LG webOS (multi-TV)

Uma skill, cinco domínios. Script `scripts/lgtv.py` (SSAP + WoL) e
`scripts/tv_touchpad.py` (binding do touchpad). Registro em
`~/.config/lgtv/tvs.json` (`{"default","tvs":{...}}`); o `tv.json` antigo é
migrado. O IP é **DHCP/dinâmico**: qualquer comando faz `discover` e atualiza o
registro.

Leia só a seção do domínio da tarefa. Detalhes de flags em
`references/commands.md`.

## 1. Escolher a TV ativa (sempre antes de operar)

Se a TV ativa for incerta:

1. `python3 scripts/lgtv.py list`
2. Uma `question` com uma opção por TV (`label` + `host`) + "Descobrir na rede".
3. Sem TVs, ou se escolher descobrir: `discover` → `pair --host <IP> --label "<nome>"`.
4. `use <nome>` para tornar ativa.

`pair` mostra um **prompt na TV**: avise o usuário para aceitar na tela. Não
re-pareie se já houver `client-key`.

## 2. Descobrir / registrar

```bash
python3 scripts/lgtv.py discover
python3 scripts/lgtv.py list
python3 scripts/lgtv.py pair --host <IP> --label "<nome>"
python3 scripts/lgtv.py use <nome>
python3 scripts/lgtv.py remove <nome>
```

## 3. Energia

```bash
python3 scripts/lgtv.py state   # Active / Screen Off / ...
python3 scripts/lgtv.py off     # SSAP system/turnOff
python3 scripts/lgtv.py on      # Wake-on-LAN (magic packet, UDP 9/7)
```

`on` não usa SSAP: precisa do MAC salvo (`--mac` como fallback). Confirme antes
de `off`, salvo pedido explícito.

## 4. Mídia, entradas e apps

```bash
python3 scripts/lgtv.py volume | volume-set 20 | mute | unmute
python3 scripts/lgtv.py inputs | input HDMI_2
python3 scripts/lgtv.py apps | launch netflix | close <appId> | foreground
python3 scripts/lgtv.py info
python3 scripts/lgtv.py raw <uri> ['<json>']
```

Volume sempre absoluto. IDs de entrada: `HDMI_1..3`, `AV_1`, `COMP_1` (confirme
com `inputs`). Confirme o efeito com `foreground`/`volume`.

## 5. Botões e ponteiro (Magic Remote)

```bash
python3 scripts/lgtv.py key ENTER
python3 scripts/lgtv.py move 20 0
python3 scripts/lgtv.py click
python3 scripts/lgtv.py scroll 0 10
python3 scripts/tv_touchpad.py [--no-grab] [--device /dev/input/eventX]
```

- Protocolo: `getPointerInputSocket` → `netinput.pointer.sock`; mensagens
  `type:button|move|click|scroll` terminadas por linha em branco.
- O ponteiro só afeta a **UI do webOS**; em HDMI é no-op.
- Touchpad exige acesso a `/dev/input/eventX` (grupo `input`/udev). Rode em
  **background** (`nohup ... >/tmp/lgtv_touchpad.log 2>&1 &`) e encerre com
  `kill <PID>`; `--no-grab` preserva o cursor local.
- Deltas grandes: o script faz chunk ≤40. Scroll é sensível (~0.01).

## Regras

- Multi-TV: uma ativa por vez; `--tv <nome>` mira outra.
- IP dinâmico: se o host falhar, `discover` de novo.
- Relate o efeito observado (`returnValue`, `getForegroundAppInfo`) e separe
  observado de inferido.
