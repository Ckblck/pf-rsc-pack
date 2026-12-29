# pf-rsc-pack

PlayFuse resource packs, served as direct downloads.

## Java

Download: https://github.com/Ckblck/pf-rsc-pack/raw/refs/heads/main/java.zip

## Bedrock (Geyser `resource-pack-urls`)

Bedrock players download these over HTTPS instead of through the NetherNet game connection, which is slow
for large packs. Geyser accepts a remote pack only if the response is exactly `Content-Type: application/zip`
with the right `Content-Length`. `raw.githubusercontent.com` sends both. GitHub Release assets do not:
they come back as `application/octet-stream`.

| Pack | URL |
|---|---|
| PF_main | https://raw.githubusercontent.com/Ckblck/pf-rsc-pack/main/bedrock/PF_main.zip |
| FuseDungeons Vault | https://raw.githubusercontent.com/Ckblck/pf-rsc-pack/main/bedrock/FuseDungeons-Vault.zip |
| FuseDungeons Sounds (split from Vault by the publish script; players get it from their second join) | https://raw.githubusercontent.com/Ckblck/pf-rsc-pack/main/bedrock/FuseDungeons-Sounds.zip |
| GeyserModelEngine | https://raw.githubusercontent.com/Ckblck/pf-rsc-pack/main/bedrock/GeyserModelEngine.zip |
| FuseCrates Items | https://raw.githubusercontent.com/Ckblck/pf-rsc-pack/main/bedrock/FuseCrates-Items.zip |
| unicodes_guis | https://raw.githubusercontent.com/Ckblck/pf-rsc-pack/main/bedrock/unicodes_guis.zip |
| FuseDungeons MushroomFix | https://raw.githubusercontent.com/Ckblck/pf-rsc-pack/main/bedrock/FuseDungeons-MushroomFix.zip |
| GeyserDisplayEntityPack | https://raw.githubusercontent.com/Ckblck/pf-rsc-pack/main/bedrock/GeyserDisplayEntityPack.zip |
| GeyserOptionalPack | https://raw.githubusercontent.com/Ckblck/pf-rsc-pack/main/bedrock/GeyserOptionalPack.zip |
| player_skulls (Geyser's generated skull pack) | https://raw.githubusercontent.com/Ckblck/pf-rsc-pack/main/bedrock/player_skulls.zip |
| FuseActions (the ACTIONS panel) | https://raw.githubusercontent.com/Ckblck/pf-rsc-pack/main/bedrock/FuseActions.zip |
| FuseConquer (floor of the paint battles) | https://raw.githubusercontent.com/Ckblck/pf-rsc-pack/main/bedrock/FuseConquer-Turf.zip |

> [!IMPORTANT]
> **Every** pack must come from a URL. If even one pack is sent from Geyser's own disk (`packs/`, an extension, or
> Geyser's generated `player_skulls.mcpack`), Geyser logs "Mixing pack codecs..." and sends **all** packs through the
> slow game connection. Geyser's `packs/` folder must stay empty.

> [!WARNING]
> **ModelEngine ya no se actualiza solo.** Cada vez que cambies modelos, copiá el `generated_pack.zip` nuevo a
> `_incoming/`, corré el script, pusheá y reiniciá. Si no, los jugadores de Bedrock ven los modelos viejos.
> (Geyser tiene `auto-load: false` en la extensión de ModelEngine, así que solo manda la copia de este repo.)

> [!WARNING]
> **Skulls custom:** Geyser sigue generando `cache/player_skulls.mcpack` en cada arranque, y la extensión
> GeyserDisplayEntity lo descarta (`packs.skip-local-packs`). Si cambiás las skulls custom de Geyser, copiá el
> `player_skulls.mcpack` nuevo a `_incoming/`, corré el script, pusheá y reiniciá. Si no, las skulls nuevas se ven mal en Bedrock.

### FuseCrates pets on Bedrock

`bedrock/FuseCrates-ModelEngine-input.zip` holds the ModelEngine input folders of the FuseCrates pets. It is written by
`python -m fusecrates.pack.bedrock_modelengine` in the FuseCrates repo, never by hand. The GeyserModelEngine extension
(1.0.2+, `options.remote-input.urls`) downloads it at startup, so nothing is copied to the Geyser host. The same command
adds the pets' files to `_incoming/.../generated_pack.zip`; after it, run `tools/publish_bedrock.py`, push, and restart Geyser once.

### Updating a pack

1. Copy the new files from Geyser into `_incoming/` (same names as on the server; ModelEngine's pack goes in
   `_incoming/extensions/geysermodelengineextension/ResourcePack/generated_pack.zip`).
2. `python tools/publish_bedrock.py`. A pack whose content changed gets a higher version in its
   `manifest.json`, because Bedrock clients cache packs by UUID + version.
3. Commit and push `bedrock/`.
4. Wait about 5 minutes (raw.githubusercontent.com caches for 300 s), then restart Geyser.
   Geyser downloads remote packs once, at startup.
